#include <stdio.h>
#include <stdlib.h>

struct Node {
  int data;
  struct Node *next;
};
void push_back(struct Node *new_node, struct Node *head) {
  struct Node *T = head;
  while (T->next != NULL)
    T = T->next;
  struct Node *physical_new = (struct Node *)malloc(sizeof(struct Node));
  physical_new->data = new_node->data;
  free(new_node); // destroy old node
  T->next = physical_new;
}
void pop(struct Node *node, struct Node *head) {
  struct Node *T = head;
  while (T->next != node || !T->next)
    T = T->next;
  T->next = NULL;
  free(node);
}
struct Node *find(struct Node *node, struct Node *head) {
  struct Node *T = head;
  while (T->next != node || !T->next)
    T = T->next;
  return T->next;
}
void free_list(struct Node *head) {
  struct Node *T = head;
  while (T != NULL) {
    struct Node *next = T->next;
    free(T);
    T = next;
  }
}
void remove_at(struct Node *node, struct Node *head) {
  struct Node *prev = head;
  while (prev->next != node || !prev->next)
    prev = prev->next;
  struct Node *new_next = prev->next->next;
  prev->next = new_next;
  free(node);
}
void test1() {
  struct Node *head = NULL;
  struct Node *first;
  first->data = 123;
  // test push_back
  push_back(first, head);
  printf("head->data: %d\n", head->data);
  struct Node *second;
  second->data = 1231;
  push_back(second, head);
}:
int main(int argc, char *argv[]) {
  struct Node *head = NULL;
  struct Node *second = NULL;
  struct Node *third = NULL;
  // alloc space
  head = (struct Node *)malloc(sizeof(struct Node));
  second = (struct Node *)malloc(sizeof(struct Node));
  third = (struct Node *)malloc(sizeof(struct Node));
  head->data = 10;
  head->next = second;
  // test1
  test1();
  return 0;
}
}
