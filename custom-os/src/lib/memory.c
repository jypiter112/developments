#include "memory.h"
#include "klib.h"

static kmalloc_header_t *heap_start = NULL;

void kpage_lock(struct pfa_page *page) { page->locked = 1; }
void kpage_unlock(struct pfa_page *page) { page->locked = 0; }

void pfa_init(void) {
  struct pfa_stack *p = pfa_get();
  uint32_t first_frame_addr = BOOT_PFA_ADDR + sizeof(struct pfa_stack);

  boot_info->boot_pfa_page_first_addr = first_frame_addr;

  for (int i = 0; i < PFA_STACK_MAX_SIZE; i++) {
    p->arr[i].addr = first_frame_addr + ((uint32_t)i * PFA_PAGE_SIZE);
    p->arr[i].occupied = 0;
    p->arr[i].locked = 0;
    p->arr[i].permission = 0;
    p->free_idx[i] = i;
  }

  /* All frames start on the free stack */
  p->top = PFA_STACK_MAX_SIZE - 1;
}

int kpage_malloc(int perms, struct pfa_page **ret) {
  struct pfa_stack *p = pfa_get();

  if (p->top < 0) {
    kerror("pfa stack underflow: out of memory frames\n");
    return -1;
  }

  int idx = p->free_idx[p->top--];
  struct pfa_page *pg = &p->arr[idx];

  pg->occupied = 1;
  pg->locked = 0;
  pg->permission = perms;

  *ret = pg;
  return 0;
}

int kpage_free(struct pfa_page *pg) {
  struct pfa_stack *p = pfa_get();

  if (pg < p->arr || pg >= p->arr + PFA_STACK_MAX_SIZE) {
    return -1; /* Out of bounds */
  }

  if (!pg->occupied || pg->locked) {
    return -2; /* Page isn't allocated or is locked */
  }

  int idx = (int)(pg - p->arr);

  pg->occupied = 0;
  pg->permission = 0;

  /* Return page index back to free stack */
  p->top++;
  p->free_idx[p->top] = idx;

  return 0;
}

/* Initialize the heap by requesting an initial 4 KiB page frame from PFA */
void kmalloc_init(void) {
  struct pfa_page *pg = NULL;
  if (kpage_malloc(0, &pg) != 0) {
    kerror("Failed to allocate initial heap page\n");
    return;
  }

  heap_start = (kmalloc_header_t *)(uintptr_t)pg->addr;
  heap_start->size = PFA_PAGE_SIZE - sizeof(kmalloc_header_t);
  heap_start->is_free = 1;
  heap_start->next = NULL;
}

void *kmalloc(size_t size) {
  if (size == 0) return NULL;

  /* Align sizes to 4 bytes for 32-bit architecture alignment */
  size = (size + 3) & ~3;

  if (heap_start == NULL) {
    kmalloc_init();
    if (heap_start == NULL) return NULL;
  }

  kmalloc_header_t *curr = heap_start;
  kmalloc_header_t *prev = NULL;

  /* First-fit search algorithm */
  while (curr != NULL) {
    if (curr->is_free && curr->size >= size) {
      /* Split block if remaining space can fit another block header + payload */
      if (curr->size >= size + sizeof(kmalloc_header_t) + 4) {
        kmalloc_header_t *next_block = (kmalloc_header_t *)((uint8_t *)(curr + 1) + size);
        next_block->size = curr->size - size - sizeof(kmalloc_header_t);
        next_block->is_free = 1;
        next_block->next = curr->next;

        curr->size = size;
        curr->next = next_block;
      }

      curr->is_free = 0;
      return (void *)(curr + 1); /* Return memory segment right after the header */
    }

    prev = curr;
    curr = curr->next;
  }

  /* No suitable block found: request new frame from PFA to extend heap */
  struct pfa_page *new_page = NULL;
  if (kpage_malloc(0, &new_page) != 0) {
    return NULL; /* Out of physical memory */
  }

  kmalloc_header_t *new_block = (kmalloc_header_t *)(uintptr_t)new_page->addr;
  new_block->size = PFA_PAGE_SIZE - sizeof(kmalloc_header_t);
  new_block->is_free = 1;
  new_block->next = NULL;

  if (prev != NULL) {
    prev->next = new_block;
  }

  /* Retry allocation on newly added page */
  return kmalloc(size);
}

void kfree(void *ptr) {
  if (ptr == NULL) return;

  /* Find block header located directly preceding payload pointer */
  kmalloc_header_t *header = (kmalloc_header_t *)ptr - 1;
  header->is_free = 1;

  /* Coalesce adjacent free blocks to prevent fragmentation */
  kmalloc_header_t *curr = heap_start;
  while (curr != NULL && curr->next != NULL) {
    if (curr->is_free && curr->next->is_free) {
      /* Verify blocks are contiguous in physical RAM before merging */
      if ((uint8_t *)(curr + 1) + curr->size == (uint8_t *)curr->next) {
        curr->size += sizeof(kmalloc_header_t) + curr->next->size;
        curr->next = curr->next->next;
        continue; /* Re-check current block against new next block */
      }
    }
    curr = curr->next;
  }
}


/*
* Function: copies n bytes from src to dest
* src lib/klib.c
* 
* @param dest: destination pointer
* @param src: source pointer
* @param n: number of bytes to copy
* 
* @except: returns 0
*/
void *kmemcpy(void *dest, const void *src, size_t n){
  if(dest == 0 || src == 0 || n == 0){
    return 0;
  }

  char* d = (char*)dest;
  const char* s = (const char*)src;

  // forward copy
  for(size_t i = 0; i < n; i++){
    d[i] = s[i];
  }
  return dest;
}
