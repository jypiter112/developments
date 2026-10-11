#include "ide.h"
#include "ata.h"
#include <stdint.h>

#define IDE_MAX_CHUNK 255

#ifndef KLIB_H
typedef unsigned int size_t;
#endif

// reads single drive sector
// return: 0 on success, -1 on fail
/*
    drive: 1 slave, 0 os
    lba: starting sector
    count: sector count
    buf: return value
*/
// shared argument validation: returns 0 if ok, -1 if bad
static int ide_check(uint32_t lba, uint32_t n, const void *buf){
    if(!buf) return -1;
    if(lba >= ATA_LBA28_MAX) return -1;
    if(n > ATA_LBA28_MAX - lba) return -1;   // would run past the end of 28-bit space
    return 0;
}
 
int ide_read_s(uint8_t drive, uint32_t lba, uint32_t n, void *buf){
    if(ide_check(lba, n, buf) < 0) return -1;
    uint8_t *p = (uint8_t*)buf;
 
    while(n > 0){
        uint8_t chunk = (n > IDE_MAX_CHUNK) ? IDE_MAX_CHUNK : (uint8_t)n;
        if(ata_read(drive, lba, chunk, p) < 0) return -1;
        lba += chunk;
        n   -= chunk;
        p   += (uint32_t)chunk * SECTOR_SIZE;
    }
    return 0;
}
 
int ide_write_s(uint8_t drive, uint32_t lba, uint32_t n, const void *buf){
    if(ide_check(lba, n, buf) < 0) return -1;
    const uint8_t *p = (const uint8_t*)buf;
 
    while(n > 0){
        uint8_t chunk = (n > IDE_MAX_CHUNK) ? IDE_MAX_CHUNK : (uint8_t)n;
        if(ata_write(drive, lba, chunk, p) < 0) return -1;
        lba += chunk;
        n   -= chunk;
        p   += (uint32_t)chunk * SECTOR_SIZE;
    }
    return 0;
}
