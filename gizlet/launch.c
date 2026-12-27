#define _POSIX_C_SOURCE 200809L

#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

/*
 * Gizlet OS launcher for Pocket Native 0.7.5.
 *
 * It shows the upstream manager, follows its "next" marker into a game, and
 * goes back to the manager after the game ends. Writable state is under
 * GIZLET_SAVE_DIR; the Gizlet package stays read-only.
 */

struct paths {
    char root[PATH_MAX];
    char app_engine[PATH_MAX];
    char executable[PATH_MAX];
    char titles[PATH_MAX];
    char config[PATH_MAX];
    char manage_data[PATH_MAX];
    char drivers[PATH_MAX];
    char runtime_bin[PATH_MAX];
};

static int join(char *out, size_t size, const char *left, const char *right) {
    /*
     * Some callers grow a path in place (join(buffer, ..., buffer, part)).
     * snprintf does not allow its destination to overlap an input, and glibc
     * can corrupt that path, so format into a temporary first.
     */
    char result[PATH_MAX];
    int wrote = snprintf(result, sizeof(result), "%s%s%s", left, right[0] == '\0' ? "" : "/", right);
    if (wrote <= 0 || (size_t)wrote >= size || (size_t)wrote >= sizeof(result)) {
        return 0;
    }
    memcpy(out, result, (size_t)wrote + 1);
    return 1;
}

static int make_dir(const char *path) {
    if (mkdir(path, 0700) == 0 || errno == EEXIST) {
        return 1;
    }
    return 0;
}

static int make_dirs(const char *path) {
    char buffer[PATH_MAX];
    size_t length = strlen(path);
    if (length == 0 || length >= sizeof(buffer)) {
        return 0;
    }
    memcpy(buffer, path, length + 1);
    for (char *at = buffer + 1; *at != '\0'; ++at) {
        if (*at != '/') {
            continue;
        }
        *at = '\0';
        if (!make_dir(buffer)) {
            return 0;
        }
        *at = '/';
    }
    return make_dir(buffer);
}

static int path_exists(const char *path) {
    struct stat info;
    return stat(path, &info) == 0;
}

static void report_error(const char *save, const char *message) {
    char path[PATH_MAX];
    if (join(path, sizeof(path), save, "launch-error.txt")) {
        FILE *file = fopen(path, "w");
        if (file != NULL) {
            fprintf(file, "%s\n", message);
            fclose(file);
        }
    }
    fprintf(stderr, "Pocket Native Gizlet: %s\n", message);
}

/*
 * The app directory is mounted at a new /run/gizlet/mnt/native-... path on
 * each launch. Launcher-created links therefore have to follow the current
 * mount; a real directory in the save folder (from older test builds) wins
 * and is left untouched.
 */
static int link_current(const char *target, const char *link_path) {
    struct stat info;
    if (!path_exists(target)) {
        return 1;
    }
    if (lstat(link_path, &info) == 0) {
        if (!S_ISLNK(info.st_mode)) {
            return 1;
        }
        if (unlink(link_path) != 0) {
            return 0;
        }
    }
    return symlink(target, link_path) == 0;
}

static int valid_next_id(const char *id) {
    size_t length = strlen(id);
    if (length == 0 || length >= 64) {
        return 0;
    }
    for (const char *at = id; *at != '\0'; ++at) {
        unsigned char c = (unsigned char)*at;
        if (!(isalnum(c) || c == '-' || c == '_')) {
            return 0;
        }
    }
    return 1;
}

/* Read and consume a Pocket Native `next` marker. */
static int take_next_id(const char *path, char *id, size_t size) {
    FILE *file = fopen(path, "r");
    if (file == NULL) {
        return 0;
    }
    if (fgets(id, (int)size, file) == NULL) {
        fclose(file);
        unlink(path);
        return 0;
    }
    fclose(file);
    size_t length = strlen(id);
    while (length > 0 && isspace((unsigned char)id[length - 1])) {
        id[--length] = '\0';
    }
    char *start = id;
    while (isspace((unsigned char)*start)) {
        ++start;
    }
    if (start != id) {
        memmove(id, start, strlen(start) + 1);
    }
    if (!valid_next_id(id)) {
        unlink(path);
        return 0;
    }
    unlink(path);
    return 1;
}

static int copy_file_string(const char *path, char *out, size_t size) {
    FILE *file = fopen(path, "r");
    if (file == NULL) {
        return 0;
    }
    size_t bytes = fread(out, 1, size - 1, file);
    fclose(file);
    out[bytes] = '\0';
    while (bytes > 0 && (out[bytes - 1] == '\n' || out[bytes - 1] == '\r')) {
        out[--bytes] = '\0';
    }
    return 1;
}

static int spawn_and_wait(const char *program, char *const arguments[], const char *cwd) {
    pid_t child = fork();
    if (child < 0) {
        return -1;
    }
    if (child == 0) {
        if (chdir(cwd) != 0) {
            _exit(126);
        }
        execv(program, arguments);
        _exit(127);
    }
    int status = 0;
    while (waitpid(child, &status, 0) < 0) {
        if (errno != EINTR) {
            return -1;
        }
    }
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    if (WIFSIGNALED(status)) {
        return 128 + WTERMSIG(status);
    }
    return 1;
}

int main(void) {
    const char *app = getenv("GIZLET_APP_DIR");
    const char *save = getenv("GIZLET_SAVE_DIR");
    if (app == NULL || app[0] == '\0' || save == NULL || save[0] == '\0') {
        fputs("Pocket Native Gizlet: GIZLET_APP_DIR and GIZLET_SAVE_DIR are required\n", stderr);
        return 2;
    }

    struct paths paths;
    if (!join(paths.root, sizeof(paths.root), save, "library") ||
        !join(paths.app_engine, sizeof(paths.app_engine), app, "engine") ||
        !join(paths.executable, sizeof(paths.executable), paths.app_engine, "pocket-native") ||
        !join(paths.titles, sizeof(paths.titles), paths.app_engine, "titles") ||
        !join(paths.config, sizeof(paths.config), paths.root, "config") ||
        !join(paths.manage_data, sizeof(paths.manage_data), paths.config, "manage") ||
        !join(paths.drivers, sizeof(paths.drivers), paths.root, "no-carried-drivers")) {
        report_error(save, "a path is too long");
        return 2;
    }

    const char *runtime = getenv("GIZLET_RUNTIME_1");
    if (runtime == NULL || runtime[0] == '\0') {
        runtime = "/data/device/runtime/1";
    }
    if (!join(paths.runtime_bin, sizeof(paths.runtime_bin), runtime, "bin/gizlet-run")) {
        report_error(save, "the Gizlet runtime path is too long");
        return 2;
    }

    const char *dirs[] = {paths.root, paths.config, paths.manage_data, NULL};
    for (size_t at = 0; dirs[at] != NULL; ++at) {
        if (!make_dirs(dirs[at])) {
            report_error(save, "could not create the writable Pocket Native directory");
            return 1;
        }
    }
    const char *children[] = {
        "games", "roms", "saves", "mods", "cheats", "textures", "amiibo", "filters", "engine",
    };
    for (size_t at = 0; at < sizeof(children) / sizeof(children[0]); ++at) {
        char child[PATH_MAX];
        if (!join(child, sizeof(child), paths.root, children[at]) || !make_dirs(child)) {
            report_error(save, "could not create the Pocket Native library folders");
            return 1;
        }
    }

    struct { const char *name; const char *source; } links[] = {
        {"tools", "tools"},
        {"titles", "titles"},
        {"pocket-native", "pocket-native"},
    };
    char engine_dir[PATH_MAX];
    if (!join(engine_dir, sizeof(engine_dir), paths.root, "engine")) {
        report_error(save, "the engine save directory path is too long");
        return 1;
    }
    for (size_t at = 0; at < sizeof(links) / sizeof(links[0]); ++at) {
        char source[PATH_MAX], link_path[PATH_MAX];
        if (!join(source, sizeof(source), paths.app_engine, links[at].source) ||
            !join(link_path, sizeof(link_path), engine_dir, links[at].name)) {
            report_error(save, "a link path is too long");
            return 1;
        }
        if (!link_current(source, link_path)) {
            report_error(save, "could not expose the read-only engine tools in the save folder");
            return 1;
        }
    }

    if (setenv("ZAKURO_ROOT", paths.root, 1) != 0 ||
        setenv("ZAKURO_FAST", "1", 1) != 0 ||
        setenv("ZAKURO_KMS", "1", 1) != 0 ||
        /*
         * Gizlet's experimental G31 userspace stack rejects one of Pocket
         * Native's GLES shaders ("missing vertex attribute"). Request the
         * stable Mesa/Panfrost stack for this app only; the inner
         * gizlet-run call resolves GIZLET_GPU_DRIVER again.
         */
        setenv("GIZLET_GPU_DRIVER", "mesa", 1) != 0 ||
        setenv("POCKET_NATIVE_TITLES", paths.titles, 1) != 0 ||
        setenv("POCKET_NATIVE_CONFIG", paths.config, 1) != 0 ||
        setenv("POCKET_NATIVE_CARRIED_DRIVERS", paths.drivers, 1) != 0 ||
        unsetenv("POCKET_NATIVE_POWER") != 0) {
        report_error(save, "could not set the Pocket Native environment");
        return 1;
    }

    char current[64] = "manage";
    int managing = 1;
    for (;;) {
        char data[PATH_MAX], game_dir[PATH_MAX], rom[PATH_MAX], log_path[PATH_MAX];
        char shader_manifest[PATH_MAX], vertex_list[PATH_MAX], recompiled[PATH_MAX];
        char next_path[PATH_MAX], drops_path[PATH_MAX];

        if (managing) {
            strcpy(data, paths.manage_data);
            strcpy(rom, "--manage");
            if (!join(recompiled, sizeof(recompiled), paths.app_engine, "title.so") ||
                !join(vertex_list, sizeof(vertex_list), paths.app_engine, "vertex/vertex.txt")) {
                report_error(save, "a manager path is too long");
                return 1;
            }
            if (strcmp(current, "manage") != 0) {
                strcpy(current, "manage");
            }
        } else if (strcmp(current, "download-play") == 0) {
            if (!join(game_dir, sizeof(game_dir), paths.root, "games/download-play") ||
                !join(data, sizeof(data), paths.root, "saves/download-play") ||
                !join(recompiled, sizeof(recompiled), game_dir, "title.so") ||
                !join(vertex_list, sizeof(vertex_list), game_dir, "vertex/vertex.txt") ||
                !join(next_path, sizeof(next_path), game_dir, "next")) {
                report_error(save, "a Download Play path is too long");
                return 1;
            }
            strcpy(rom, game_dir);
        } else if (strncmp(current, "00040001", 8) == 0) {
            if (!join(game_dir, sizeof(game_dir), paths.root, "games/download-play") ||
                !join(game_dir, sizeof(game_dir), game_dir, current) ||
                !join(data, sizeof(data), paths.root, "saves") ||
                !join(data, sizeof(data), data, current) ||
                !join(rom, sizeof(rom), paths.root, "roms") ||
                !join(rom, sizeof(rom), rom, current) ||
                !join(recompiled, sizeof(recompiled), game_dir, "title.so") ||
                !join(vertex_list, sizeof(vertex_list), game_dir, "vertex/vertex.txt") ||
                !join(next_path, sizeof(next_path), game_dir, "next")) {
                report_error(save, "a Download Play child path is too long");
                return 1;
            }
            strncat(rom, ".3ds", sizeof(rom) - strlen(rom) - 1);
        } else {
            if (!join(game_dir, sizeof(game_dir), paths.root, "games") ||
                !join(game_dir, sizeof(game_dir), game_dir, current) ||
                !join(data, sizeof(data), paths.root, "saves") ||
                !join(data, sizeof(data), data, current) ||
                !join(rom, sizeof(rom), paths.root, "roms") ||
                !join(rom, sizeof(rom), rom, current) ||
                !join(recompiled, sizeof(recompiled), game_dir, "title.so") ||
                !join(vertex_list, sizeof(vertex_list), game_dir, "vertex/vertex.txt") ||
                !join(next_path, sizeof(next_path), game_dir, "next")) {
                report_error(save, "a game path is too long");
                return 1;
            }
            strncat(rom, ".3ds", sizeof(rom) - strlen(rom) - 1);
        }

        if (managing) {
            /* The manager's own next marker is beside its read-only binary copy
               under the writable engine folder, matching Folders::engine(). */
            if (!join(next_path, sizeof(next_path), paths.root, "engine/next")) {
                report_error(save, "the manager next path is too long");
                return 1;
            }
        }
        if (!join(log_path, sizeof(log_path), data, "log.txt") ||
            !join(shader_manifest, sizeof(shader_manifest), data, "shaders.txt") ||
            !join(drops_path, sizeof(drops_path), data, "drops.txt") ||
            !make_dirs(data)) {
            report_error(save, "could not prepare this game's data folder");
            return 1;
        }

        if (setenv("ZAKURO_DATA", data, 1) != 0 ||
            setenv("ZAKURO_RECOMPILED", recompiled, 1) != 0 ||
            setenv("ZAKURO_SHADER_MANIFEST", shader_manifest, 1) != 0 ||
            setenv("ZAKURO_VERTEX_LIST", vertex_list, 1) != 0 ||
            setenv("POCKET_NATIVE_LOG", log_path, 1) != 0 ||
            unsetenv("ZAKURO_DROP_DRAWS") != 0) {
            report_error(save, "could not set this Pocket Native run's environment");
            return 1;
        }
        char drops[4096];
        if (copy_file_string(drops_path, drops, sizeof(drops)) && drops[0] != '\0') {
            (void)setenv("ZAKURO_DROP_DRAWS", drops, 1);
        }

        const char *cwd = managing ? paths.app_engine : game_dir;
        const char *argument = managing ? "--manage" : rom;
        int status;
        if (access(paths.runtime_bin, X_OK) == 0) {
            char *arguments[] = {paths.runtime_bin, paths.executable, (char *)argument, NULL};
            status = spawn_and_wait(paths.runtime_bin, arguments, cwd);
        } else {
            char *arguments[] = {paths.executable, (char *)argument, NULL};
            status = spawn_and_wait(paths.executable, arguments, cwd);
        }
        if (status < 0) {
            report_error(save, "could not start Pocket Native");
            return 1;
        }

        if (status == 3) {
            continue;
        }
        if (status == 4) {
            char next[64];
            if (take_next_id(next_path, next, sizeof(next))) {
                strncpy(current, next, sizeof(current) - 1);
                current[sizeof(current) - 1] = '\0';
                managing = 0;
                continue;
            }
        }
        if (managing) {
            if (status != 0) {
                report_error(save, "the Pocket Native manager ended with an error status");
            }
            return status;
        }
        if (status != 0) {
            FILE *log = fopen(log_path, "a");
            if (log != NULL) {
                fprintf(log, "Pocket Native exit status %d\n", status);
                fclose(log);
            }
        }
        managing = 1;
        strcpy(current, "manage");
    }
}
