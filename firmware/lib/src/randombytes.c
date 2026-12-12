#include <errno.h>
#include <fcntl.h>
#include <stdlib.h>
#include <unistd.h>

/* TweetNaCl declares randombytes(u8*, u64). We only need it to satisfy the
 * linker for the vendored keypair functions; TwinSlot signs on the host.
 * Target builds use /dev/urandom, which QNX provides. */
void randombytes(unsigned char *x, unsigned long long n)
{
    int fd;
    unsigned long long done = 0;

    fd = open("/dev/urandom", O_RDONLY);
    if (fd < 0) {
        abort();
    }
    while (done < n) {
        ssize_t r = read(fd, x + done, (size_t)(n - done));
        if (r <= 0) {
            if (r < 0 && errno == EINTR) {
                continue;
            }
            close(fd);
            abort();
        }
        done += (unsigned long long)r;
    }
    close(fd);
}
