#define _POSIX_C_SOURCE 200809L

#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

/*
 * Minimal Gizlet OS launcher for the Pocket Native 0.7.5 manager screen.
 *
 * This is the phase-A smoke test only: it starts the upstream `--manage`
 * screen with writable state under GIZLET_SAVE_DIR and does not start games
 * or run the recompiler.
 */

static int join(char *out, size_t size, const char *left, const char *right) {
    int wrote = snprintf(out, size, "%s%s%s", left, right[0] == '\0' ? "" : "/", right);
    return wrote > 0 && (size_t)wrote < size;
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

int main(void) {
    const char *app = getenv("GIZLET_APP_DIR");
    const char *save = getenv("GIZLET_SAVE_DIR");
    if (app == NULL || app[0] == '\0' || save == NULL || save[0] == '\0') {
        fputs("Pocket Native Gizlet: GIZLET_APP_DIR and GIZLET_SAVE_DIR are required\n", stderr);
        return 2;
    }

    char root[PATH_MAX], engine_dir[PATH_MAX], executable[PATH_MAX], titles[PATH_MAX];
    char config[PATH_MAX], manage_data[PATH_MAX], log[PATH_MAX], shader_manifest[PATH_MAX];
    char vertex_list[PATH_MAX], recompiled[PATH_MAX], drivers[PATH_MAX];
    if (!join(root, sizeof(root), save, "library") ||
        !join(engine_dir, sizeof(engine_dir), app, "engine") ||
        !join(executable, sizeof(executable), engine_dir, "pocket-native") ||
        !join(titles, sizeof(titles), engine_dir, "titles") ||
        !join(config, sizeof(config), root, "config") ||
        !join(manage_data, sizeof(manage_data), config, "manage") ||
        !join(log, sizeof(log), manage_data, "log.txt") ||
        !join(shader_manifest, sizeof(shader_manifest), manage_data, "shaders.txt") ||
        !join(vertex_list, sizeof(vertex_list), engine_dir, "vertex/vertex.txt") ||
        !join(recompiled, sizeof(recompiled), engine_dir, "title.so") ||
        !join(drivers, sizeof(drivers), root, "no-carried-drivers")) {
        report_error(save, "a path is too long");
        return 2;
    }

    const char *dirs[] = {
        root, config, manage_data,
        NULL,
    };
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
        if (!join(child, sizeof(child), root, children[at]) || !make_dirs(child)) {
            report_error(save, "could not create the Pocket Native library folders");
            return 1;
        }
    }

    if (setenv("ZAKURO_ROOT", root, 1) != 0 ||
        setenv("ZAKURO_DATA", manage_data, 1) != 0 ||
        setenv("ZAKURO_FAST", "1", 1) != 0 ||
        setenv("ZAKURO_KMS", "1", 1) != 0 ||
        /*
         * Gizlet's experimental G31 userspace stack rejects one of Pocket
         * Native's GLES shaders ("missing vertex attribute"). Request the
         * stable Mesa/Panfrost stack for this app only; the inner
         * gizlet-run call resolves GIZLET_GPU_DRIVER again.
         */
        setenv("GIZLET_GPU_DRIVER", "mesa", 1) != 0 ||
        setenv("ZAKURO_RECOMPILED", recompiled, 1) != 0 ||
        setenv("ZAKURO_SHADER_MANIFEST", shader_manifest, 1) != 0 ||
        setenv("ZAKURO_VERTEX_LIST", vertex_list, 1) != 0 ||
        setenv("POCKET_NATIVE_TITLES", titles, 1) != 0 ||
        setenv("POCKET_NATIVE_CONFIG", config, 1) != 0 ||
        setenv("POCKET_NATIVE_LOG", log, 1) != 0 ||
        setenv("POCKET_NATIVE_CARRIED_DRIVERS", drivers, 1) != 0 ||
        unsetenv("POCKET_NATIVE_POWER") != 0) {
        report_error(save, "could not set the Pocket Native environment");
        return 1;
    }

    if (chdir(engine_dir) != 0) {
        report_error(save, "could not enter the engine directory");
        return 1;
    }

    const char *runtime = getenv("GIZLET_RUNTIME_1");
    if (runtime == NULL || runtime[0] == '\0') {
        runtime = "/data/device/runtime/1";
    }
    char gizlet_run[PATH_MAX];
    if (!join(gizlet_run, sizeof(gizlet_run), runtime, "bin/gizlet-run")) {
        report_error(save, "the Gizlet runtime path is too long");
        return 1;
    }

    if (path_exists(gizlet_run)) {
        execl(gizlet_run, gizlet_run, executable, "--manage", (char *)NULL);
    } else {
        execl(executable, executable, "--manage", (char *)NULL);
    }

    report_error(save, "could not start Pocket Native");
    return 127;
}
