// SPDX-License-Identifier: Apache-2.0
#include <libvhdi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int marker(libvhdi_file_t *file, off64_t offset, size_t length,
                  unsigned char expected, libvhdi_error_t **error)
{
    unsigned char data[4096];
    if (libvhdi_file_read_buffer_at_offset(file, data, length, offset, error)
        != (ssize_t)length) return 0;
    for (size_t i = 0; i < length; ++i) {
        if (data[i] != expected) {
            fprintf(stderr, "Offset %lld expected %02x, got %02x\n",
                    (long long)offset + i, expected, data[i]);
            return 0;
        }
    }
    return 1;
}

int main(int argc, char **argv)
{
    if (argc != 4) return 2;
    const size_t sector = atoi(argv[2]);
    if (sector != 512 && sector != 4096) return 2;
    const off64_t boundary = (off64_t)sector << 23;
    const size64_t block = 2 * 1024 * 1024;
    const int fixed = !strcmp(argv[3], "fixed");
    libvhdi_file_t *file = NULL;
    libvhdi_error_t *error = NULL;
    size64_t size = 0;
    uint32_t bytes_per_sector = 0;
    uint32_t disk = 0;
    if (libvhdi_file_initialize(&file, &error) != 1 ||
        libvhdi_file_open(file, argv[1], libvhdi_get_access_flags_read(), &error) != 1 ||
        libvhdi_file_get_media_size(file, &size, &error) != 1 ||
        libvhdi_file_get_bytes_per_sector(file, &bytes_per_sector, &error) != 1 ||
        libvhdi_file_get_disk_type(file, &disk, &error) != 1 ||
        size != boundary + 2 * block || bytes_per_sector != sector ||
        disk != (fixed ? LIBVHDI_DISK_TYPE_FIXED : LIBVHDI_DISK_TYPE_DYNAMIC) ||
        !marker(file, boundary - sector, sector, 'A', &error) ||
        !marker(file, boundary, sector, 'B', &error) ||
        !marker(file, boundary + block, sector, 'C', &error) ||
        libvhdi_file_close(file, &error) != 0 ||
        libvhdi_file_free(&file, &error) != 1) {
        fprintf(stderr, "VHDX metadata or boundary read failed\n");
        if (error) {
            libvhdi_error_backtrace_fprint(error, stderr);
            libvhdi_error_free(&error);
        }
        return 1;
    }
    return 0;
}
