#include <stdlib.h>
#define HelloWorld(...) printf("Hello world\n")
#define print "Hello World"

int main(int argc, char *argv[]) {
  HelloWorld(print);
  return EXIT_SUCCESS;
}
