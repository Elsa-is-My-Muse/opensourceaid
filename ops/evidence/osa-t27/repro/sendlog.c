/*
 * Counts send() results while running ftps_client_tests, to show how often the
 * socket accepted a partial TLS record (SHORT) or returned EAGAIN.
 *
 * Build: cc -shared -fPIC -O2 -o sendlog.so sendlog.c -ldl
 * Run:   LD_PRELOAD=./sendlog.so ./tests/ftps_client_tests \
 *          -tc="an upload over TLS to a slow server is complete"
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdio.h>
#include <sys/socket.h>
#include <unistd.h>

static ssize_t (*real_send)(int, const void *, size_t, int);
static long ok_count, eagain_count, short_count, err_count;
static size_t ok_bytes;

static void report(void) __attribute__((destructor));
static void report(void)
{
    dprintf(2, "SENDLOG ok=%ld bytes=%zu eagain=%ld short=%ld err=%ld\n",
            ok_count, ok_bytes, eagain_count, short_count, err_count);
}

ssize_t send(int fd, const void *buf, size_t len, int flags)
{
    if (!real_send)
        real_send = (ssize_t (*)(int, const void *, size_t, int))dlsym(RTLD_NEXT, "send");
    ssize_t result = real_send(fd, buf, len, flags);
    if (result == (ssize_t)len)
    {
        ok_count++;
        ok_bytes += (size_t)result;
    }
    else if (result < 0 && (errno == EAGAIN || errno == EWOULDBLOCK))
    {
        eagain_count++;
    }
    else if (result > 0)
    {
        short_count++;
        ok_bytes += (size_t)result;
    }
    else
    {
        err_count++;
    }
    return result;
}
