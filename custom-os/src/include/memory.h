#ifndef MEM_H
#define MEM_H

#include "klib.h"
#include <stdint.h>

/*
    Page frame allocator

    Physical layout (must match boot/boot.asm):
      0x00000500  boot_info (kernel + boot PFA locations)
      0x00001000  kernel image
      0x00003800  boot page frame allocator
*/

#define KERNEL_ADDR 0x00001000u
#define KERNEL_MAX_SIZE 0x00002800u /* 20 sectors = 10 KiB */

#define BOOT_PFA_ADDR (KERNEL_ADDR + KERNEL_MAX_SIZE) /* 0x3800 */
#define BOOT_PFA_MAX_SIZE 0x00004000u /* 16 KiB, stays below 0x7C00 */

#define BOOT_INFO_ADDR 0x00000500u

#define PFA_STACK_MAX_SIZE 3
#define PFA_PAGE_SIZE 4096

typedef struct boot_info {
  uint32_t kernel_location;
  uint32_t boot_pfa_location;
  uint32_t boot_pfa_page_first_addr;
} boot_info_t;

struct pfa_page {
  uint32_t addr; /* physical address of the 4 KiB frame */
  uint8_t occupied;
  uint8_t locked;
  uint8_t permission;
};

struct pfa_stack {
  struct pfa_page arr[PFA_STACK_MAX_SIZE];
  int free_idx[PFA_STACK_MAX_SIZE]; /* indices of free entries */
  int top;                          /* index of top free entry, -1 = empty */
};

// #define pfa_stack ((struct pfa_stack_t *)BOOT_PFA_ADDR)

#define boot_info ((boot_info_t *)BOOT_INFO_ADDR)
// get pfa
static inline struct pfa_stack *pfa_get(void) {
  return (struct pfa_stack *)(uintptr_t)boot_info->boot_pfa_location;
}
static inline struct pfa_page *pfa_first_page_get(void) {
  return (struct pfa_page *)(uintptr_t)boot_info->boot_pfa_page_first_addr;
}

// set pfa
static inline void pfa_init(void) {
  // set first page addr;
  struct pfa_stack *p = pfa_get();
  for (int i = 0; i < PFA_STACK_MAX_SIZE; i++) {
    // double check that this calculates the right address
    p->arr[i].addr = boot_info->boot_pfa_location + sizeof(struct pfa_stack) +
                     (uint32_t)i * PFA_PAGE_SIZE;
    p->arr[i].occupied = 0;
    p->arr[i].locked = 0;
    p->arr[i].permission = 0;
    p->free_idx[i] = i;
  }
  p->top = PFA_STACK_MAX_SIZE - 1;

  // check other locations
  // set first page address
  boot_info->boot_pfa_page_first_addr =
      BOOT_PFA_ADDR + sizeof(struct pfa_stack);

  // create first page
  struct pfa_page pg;
  pg.addr = boot_info->boot_pfa_page_first_addr; // assign physical addr
  pg.occupied = 1;
  pg.locked = 0;
  pg.permission = 0;

  // write ti pfa stack
  p->arr[0] = pg; // assing virt addr
}

#endif
