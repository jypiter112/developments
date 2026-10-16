#ifndef MEM_H
#define MEM_H

#include <stdint.h>
#include <stddef.h>

#define KERNEL_ADDR 0x00001000u
#define KERNEL_MAX_SIZE 0x00002800u /* 20 sectors = 10 KiB */

#define BOOT_PFA_ADDR (KERNEL_ADDR + KERNEL_MAX_SIZE) /* 0x3800 */
#define BOOT_PFA_MAX_SIZE 0x00004000u /* 16 KiB, stays below 0x7C00 */

#define BOOT_INFO_ADDR 0x00000500u

#define PFA_STACK_MAX_SIZE 16 /* Expanded frame count */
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

/* Header structure prepended to every kmalloc allocation block */
typedef struct kmalloc_header {
  size_t size;                   /* Size of payload block */
  uint8_t is_free;               /* 1 if block is free, 0 if allocated */
  struct kmalloc_header *next;   /* Pointer to next block in heap */
} kmalloc_header_t;

#define boot_info ((boot_info_t *)BOOT_INFO_ADDR)

static inline struct pfa_stack *pfa_get(void) {
  return (struct pfa_stack *)(uintptr_t)boot_info->boot_pfa_location;
}

static inline struct pfa_page *pfa_first_page_get(void) {
  return (struct pfa_page *)(uintptr_t)boot_info->boot_pfa_page_first_addr;
}

/* Functions */
void pfa_init(void);
void kpage_lock(struct pfa_page *page);
void kpage_unlock(struct pfa_page *page);
int kpage_malloc(int perms, struct pfa_page **ret);
int kpage_free(struct pfa_page *pg);

/* Heap Allocator Functions */
void kmalloc_init(void);
void *kmalloc(size_t size);
void kfree(void *ptr);
void *kmemcpy(void *, const void *, size_t);
#endif