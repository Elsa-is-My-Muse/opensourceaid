/*
 * Reproduction aid for FujiNetWIFI/fujinet-firmware #2952 on Linux.
 *
 * On Linux the loopback socket buffers auto-tune and poll(POLLOUT) reports a
 * socket writable only when at least half of SO_SNDBUF is free, so a 16 KB TLS
 * record always fits and the mbedTLS backend never sees WANT_WRITE during the
 * 3,000,000-byte upload. macOS reports writable with less room, which is why
 * ftps_client_tests fails there every time. This preload clamps SO_SNDBUF and
 * the listener's SO_RCVBUF to small values so the same partial-write path is
 * exercised on Linux.
 *
 * Build: cc -shared -fPIC -O2 -o smallbuf.so smallbuf.c -ldl
 * Run:   LD_PRELOAD=./smallbuf.so ./tests/ftps_client_tests \
 *          -tc="an upload over TLS to a slow server is complete"
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <sys/socket.h>
#include <unistd.h>

static int (*real_setsockopt)(int, int, int, const void *, socklen_t);
static int (*real_listen)(int, int);

int setsockopt(int fd, int level, int optname, const void *optval, socklen_t optlen)
{
    if (!real_setsockopt)
        real_setsockopt = (int (*)(int, int, int, const void *, socklen_t))dlsym(RTLD_NEXT, "setsockopt");
    if (level == SOL_SOCKET && optname == SO_SNDBUF && optval && optlen >= sizeof(int))
    {
        int requested = *(const int *)optval;
        if (requested > 2048)
        {
            int clamped = 2048;
            return real_setsockopt(fd, level, optname, &clamped, sizeof clamped);
        }
    }
    return real_setsockopt(fd, level, optname, optval, optlen);
}

int listen(int fd, int backlog)
{
    int size = 2048;
    if (!real_listen)
        real_listen = (int (*)(int, int))dlsym(RTLD_NEXT, "listen");
    real_setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &size, sizeof size);
    return real_listen(fd, backlog);
}
