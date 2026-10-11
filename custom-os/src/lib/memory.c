#include "memory.h"
#include "klib.h"

void kpage_lock(struct pfa_page *page) { page->locked = 1; }
void kpage_unlock(struct pfa_page *page) { page->locked = 0; }

// basically initializes new pfa page
int kpage_malloc(int perms, struct pfa_page **ret) {
  struct pfa_stack *p = pfa_get();

  if (p->top > PFA_STACK_MAX_SIZE) {
    kerror("pfa stack overflow\n");
    return -1;
  }

  int idx = p->free_idx[p->top--];
  struct pfa_page *pg = &p->arr[idx]; // maps to physical address

  pg->occupied = 1;
  pg->locked = 0;
  pg->permission = perms;
  pg->addr = pfa_first_page_get()->addr +
             (idx * PFA_PAGE_SIZE); // assing physical address

  *ret = pg;

  return 0;
}

int kpage_free(struct pfa_page *pg) {
  struct pfa_stack *p = pfa_get();

  if (pg < p->arr || pg >= p->arr + PFA_STACK_MAX_SIZE) {
    return -1;
  }

  if (!pg->occupied || pg->locked) {
    return -2;
  }

  int idx = (int)(pg - p->arr);
  return 0;
}
