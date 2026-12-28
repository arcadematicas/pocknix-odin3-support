// SPDX-License-Identifier: GPL-2.0-or-later
/*
 * Switches rsinput's paddle_grips per game. With Steam Input on for the game the paddles are two back buttons it can
 * remap, otherwise they send the buttons they copy. Steam starts every game through its reaper and gives it
 * EnableConfiguratorSupport, the controller types Steam Input handles for that game.
 */
#define _GNU_SOURCE
#include <ctype.h>
#include <dirent.h>
#include <err.h>
#include <fcntl.h>
#include <glob.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/inotify.h>
#include <sys/syscall.h>
#include <unistd.h>

#define XBOX_SUPPORT 2

#define GRIPS "/sys/module/rsinput/parameters/paddle_grips"
#define REAPER_DIRS "/home/*/.local/share/Steam/steamrtarm64"

static size_t read_proc(int pid, const char *name, char *buf, size_t size)
{
    char path[64];
    size_t len;
    FILE *f;

    snprintf(path, sizeof(path), "/proc/%d/%s", pid, name);
    f = fopen(path, "r");
    if (!f)
        return 0;
    len = fread(buf, 1, size - 1, f);
    fclose(f);
    buf[len] = '\0';
    return len;
}

/* The value of the NUL-separated entry starting with prefix. */
static const char *find_entry(const char *buf, size_t len, const char *prefix)
{
    for (const char *p = buf; p < buf + len; p += strlen(p) + 1)
        if (!strncmp(p, prefix, strlen(prefix)))
            return p + strlen(prefix);
    return NULL;
}

static void set_grips(int on)
{
    int fd = open(GRIPS, O_WRONLY);

    if (fd < 0 || write(fd, on ? "1" : "0", 1) != 1)
        err(1, GRIPS);
    close(fd);
}

/* The newest game Steam runs, 0 without one. */
static int newest_game(void)
{
    static char cmdline[65536];
    struct dirent *entry;
    DIR *proc = opendir("/proc");
    int newest = 0;

    if (!proc)
        err(1, "/proc");
    while ((entry = readdir(proc))) {
        int pid = isdigit((unsigned char)entry->d_name[0]) ? atoi(entry->d_name) : 0;

        if (pid > newest && find_entry(cmdline, read_proc(pid, "cmdline", cmdline, sizeof(cmdline)), "SteamLaunch"))
            newest = pid;
    }
    closedir(proc);
    return newest;
}

static int steam_input_on(int pid)
{
    static char environ_buf[262144];
    const char *support = find_entry(environ_buf, read_proc(pid, "environ", environ_buf, sizeof(environ_buf)),
                                     "EnableConfiguratorSupport=");

    return support && (atoi(support) & XBOX_SUPPORT);
}

/* Steam's folder only exists once Steam has been installed by its first start. */
static void watch_reapers(int inotify)
{
    glob_t dirs;

    while (glob(REAPER_DIRS, GLOB_ONLYDIR, NULL, &dirs))
        sleep(10);
    for (size_t i = 0; i < dirs.gl_pathc; i++)
        if (inotify_add_watch(inotify, dirs.gl_pathv[i], IN_OPEN) < 0)
            err(1, "%s", dirs.gl_pathv[i]);
    globfree(&dirs);
}

static int reaper_started(int inotify)
{
    char buf[4096] __attribute__((aligned(__alignof__(struct inotify_event))));
    ssize_t len = read(inotify, buf, sizeof(buf));
    int started = 0;

    if (len <= 0)
        err(1, "inotify");
    for (char *p = buf; p < buf + len;) {
        struct inotify_event *event = (struct inotify_event *)p;

        /* Steam replaced its folder, so systemd starts this again with a new watch. */
        if (event->mask & IN_IGNORED)
            errx(1, "Steam's folder was replaced");
        started |= event->len && !strcmp(event->name, "reaper");
        p += sizeof(*event) + event->len;
    }
    return started;
}

int main(void)
{
    struct pollfd fds[2] = { { .events = POLLIN }, { .fd = -1, .events = POLLIN } };
    int game = 0;

    fds[0].fd = inotify_init1(IN_CLOEXEC);
    if (fds[0].fd < 0)
        err(1, "inotify");
    watch_reapers(fds[0].fd);

    for (;;) {
        int current = newest_game();

        if (current != game || !game) {
            if (fds[1].fd >= 0)
                close(fds[1].fd);
            fds[1].fd = current ? syscall(SYS_pidfd_open, current, 0) : -1;
            game = fds[1].fd >= 0 ? current : 0;
            set_grips(game && steam_input_on(game));
        }
        if (poll(fds, 2, -1) < 0)
            err(1, "poll");
        /* The file is opened just before the process carries its new command line. */
        if (fds[0].revents && reaper_started(fds[0].fd))
            for (int tries = 0; tries < 50 && newest_game() == game; tries++)
                usleep(2000);
        if (fds[1].fd >= 0 && fds[1].revents)
            game = 0;
    }
}
