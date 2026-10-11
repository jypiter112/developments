#ifndef IDE_H
#define IDE_H
// IDE legacy driver to read SATA drives running on IDE
// Needs a backing ATA controller on the drive to be able to read from
// IDE = integrated drive electronics

#include <stdint.h>

#define SECTOR_SIZE   512
#define ATA_LBA28_MAX 0x10000000u   // number of addressable sectors with 28-bit LBA

#define DRIVE_OS 0
#define DRIVE_SLAVE 1

// read n sectors starting at lba into buf (buf must hold n * 512 bytes)
// return: 0 on success, -1 on error (bad args, out of range, drive error)
int ide_read_s(uint8_t drive, uint32_t lba, uint32_t n, void *buf);
 
// write n sectors from buf starting at lba
int ide_write_s(uint8_t drive, uint32_t lba, uint32_t n, const void *buf);


#endif