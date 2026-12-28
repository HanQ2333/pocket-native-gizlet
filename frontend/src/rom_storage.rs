//! Where the added games' ROM copies live.
//!
//! Gizlet's fourth TF1 partition (`/media/tf1`) has much more room than the
//! ext4 data partition, but it is mounted noexec. A built `title.so` is
//! loaded as a shared object, so it has to stay on the data partition. ROM
//! data is only read, so the `roms` folder can be a symlink into the app's
//! writable `GIZLET_SHARED_DIR` on that user partition.

use std::ffi::OsString;
use std::fs;
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

use zakuro_core::folders::Folders;

/// The app's ROM directory on Gizlet's TF1 user space, when it is exposed.
pub fn shared_target() -> Option<PathBuf> {
    let shared = std::env::var_os("GIZLET_SHARED_DIR")?;
    (!shared.is_empty()).then(|| PathBuf::from(shared).join("roms"))
}

/// Whether the library's ROM directory is a symlink (to the TF1 user space).
pub fn uses_shared(folders: &Folders) -> bool {
    fs::symlink_metadata(folders.roms()).is_ok_and(|meta| meta.file_type().is_symlink())
}

fn path_size(path: &Path) -> u64 {
    let Ok(meta) = fs::metadata(path) else { return 0 };
    if meta.is_dir() {
        fs::read_dir(path).into_iter().flatten().flatten().map(|entry| path_size(&entry.path())).sum()
    } else {
        meta.len()
    }
}

/// The number of ROM bytes to copy, for the moving progress bar.
pub fn bytes(folders: &Folders) -> u64 {
    path_size(&folders.roms())
}

/// Toggle between the system data partition and the TF1 user space.
/// Returns whether the ROMs are now on the TF1 user space and records the
/// bytes copied so far in `progress`.
pub fn toggle_with_progress(folders: &Folders, progress: &AtomicU64) -> Result<bool, String> {
    if uses_shared(folders) {
        move_to_system(folders, progress)?;
        Ok(false)
    } else {
        let target = shared_target().ok_or_else(|| "TF1 shared space is not available".to_owned())?;
        move_to_shared(folders, &target, progress)?;
        Ok(true)
    }
}

fn failed(what: &str, error: std::io::Error) -> String {
    format!("{what}: {error}")
}

/// Copy everything in `from` into `to`, overwriting existing same-named files.
fn copy_contents(from: &Path, to: &Path, progress: &AtomicU64) -> Result<(), String> {
    fs::create_dir_all(to).map_err(|error| failed("could not create the TF1 ROM folder", error))?;
    for entry in fs::read_dir(from).map_err(|error| failed("could not read the ROM folder", error))? {
        let entry = entry.map_err(|error| failed("could not read the ROM folder", error))?;
        copy_item(&entry.path(), &to.join(entry.file_name()), progress)?;
    }
    Ok(())
}

fn copy_item(from: &Path, to: &Path, progress: &AtomicU64) -> Result<(), String> {
    let meta = fs::symlink_metadata(from).map_err(|error| failed("could not read a ROM file", error))?;
    if meta.is_dir() {
        fs::create_dir_all(to).map_err(|error| failed("could not create a ROM folder", error))?;
        for entry in fs::read_dir(from).map_err(|error| failed("could not read a ROM folder", error))? {
            let entry = entry.map_err(|error| failed("could not read a ROM folder", error))?;
            copy_item(&entry.path(), &to.join(entry.file_name()), progress)?;
        }
    } else if meta.is_file() {
        if let Some(parent) = to.parent() {
            fs::create_dir_all(parent).map_err(|error| failed("could not create the target ROM folder", error))?;
        }
        // Copy beside the target and put it in place only when complete, so a
        // full card cannot leave a half ROM behind.
        let mut part = OsString::from(".");
        part.push(to.file_name().unwrap_or_default());
        part.push(".part");
        let part = to.with_file_name(part);
        // `std::fs::copy` also copies the source's permission bits. Gizlet's
        // exFAT TF1 space refuses chmod with EPERM, so write the bytes and
        // let the shared mount's own ownership/mode policy apply instead.
        let copied = (|| -> io::Result<()> {
            let mut source = fs::File::open(from)?;
            let mut target = fs::File::create(&part)?;
            let mut buffer = [0u8; 256 << 10];
            loop {
                let count = source.read(&mut buffer)?;
                if count == 0 {
                    break;
                }
                target.write_all(&buffer[..count])?;
                progress.fetch_add(count as u64, Ordering::Relaxed);
            }
            Ok(())
        })();
        if let Err(error) = copied {
            let _ = fs::remove_file(&part);
            return Err(failed("could not copy a ROM to the TF1 user space", error));
        }
        if let Err(error) = fs::rename(&part, to) {
            let _ = fs::remove_file(&part);
            return Err(failed("could not finish a ROM copy", error));
        }
    } else {
        return Err(format!("{} is not a regular file or folder", from.display()));
    }
    Ok(())
}

fn move_to_shared(folders: &Folders, target: &Path, progress: &AtomicU64) -> Result<(), String> {
    let roms = folders.roms();
    let meta = fs::symlink_metadata(&roms).map_err(|error| failed("could not read the ROM folder", error))?;
    if meta.file_type().is_symlink() {
        return Ok(());
    }
    if !meta.is_dir() {
        return Err(format!("{} is not a directory", roms.display()));
    }
    copy_contents(&roms, target, progress)?;
    fs::remove_dir_all(&roms).map_err(|error| failed("could not clear the old ROM folder", error))?;
    #[cfg(unix)]
    {
        std::os::unix::fs::symlink(target, &roms).map_err(|error| failed("could not link the TF1 ROM folder", error))
    }
    #[cfg(not(unix))]
    {
        Err("TF1 user space is only supported on Gizlet OS".to_owned())
    }
}

fn move_to_system(folders: &Folders, progress: &AtomicU64) -> Result<(), String> {
    let roms = folders.roms();
    let link = fs::read_link(&roms).map_err(|error| failed("could not read the TF1 ROM link", error))?;
    let target = if link.is_absolute() { link } else { roms.parent().unwrap_or(&roms).join(link) };
    if !target.is_dir() {
        return Err(format!("{} is not a folder", target.display()));
    }
    let restored = roms.with_file_name(".roms-restored");
    if restored.exists() {
        fs::remove_dir_all(&restored).map_err(|error| failed("could not clear an old ROM restore", error))?;
    }
    copy_contents(&target, &restored, progress)?;
    if let Err(error) = fs::remove_file(&roms) {
        let _ = fs::remove_dir_all(&restored);
        return Err(failed("could not remove the TF1 ROM link", error));
    }
    if let Err(error) = fs::rename(&restored, &roms) {
        let _ = std::os::unix::fs::symlink(&target, &roms);
        return Err(failed("could not restore the ROM folder", error));
    }
    // Both copies are complete at this point: the system one is the one the
    // app uses, so the TF1 copy can go. A failure here only leaves duplicates.
    if let Err(error) = fs::remove_dir_all(&target) {
        log::warn!("could not remove the old TF1 ROM folder {}: {error}", target.display());
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn moving_the_rom_folder_to_tf1_and_back_keeps_its_files() {
        let dir = std::env::temp_dir().join(format!("pn-rom-storage-{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        let folders = Folders::new(dir.join("library"));
        fs::create_dir_all(folders.roms()).unwrap();
        fs::write(folders.rom("0004000000AA0100"), b"base").unwrap();
        fs::write(folders.roms().join("0004000000AA0100.update.3ds"), b"update").unwrap();
        assert_eq!(bytes(&folders), 10);

        let target = dir.join("shared/roms");
        let progress = AtomicU64::new(0);
        move_to_shared(&folders, &target, &progress).unwrap();
        assert!(uses_shared(&folders));
        assert_eq!(progress.load(std::sync::atomic::Ordering::Relaxed), 10);
        assert_eq!(fs::read(folders.rom("0004000000AA0100")).unwrap(), b"base");
        assert_eq!(fs::read(target.join("0004000000AA0100.update.3ds")).unwrap(), b"update");

        let progress = AtomicU64::new(0);
        move_to_system(&folders, &progress).unwrap();
        assert!(!uses_shared(&folders));
        assert_eq!(progress.load(std::sync::atomic::Ordering::Relaxed), 10);
        assert!(folders.roms().is_dir());
        assert_eq!(fs::read(folders.rom("0004000000AA0100")).unwrap(), b"base");
        assert!(!target.exists());
        let _ = fs::remove_dir_all(&dir);
    }
}
