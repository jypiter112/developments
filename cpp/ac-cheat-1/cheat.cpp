#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <iostream>
#include <limits.h>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unistd.h>
#include <unordered_map>

using namespace std;
std::string exec(const std::string &cmd) {
  std::array<char, 4096> buffer;
  std::string result;

  std::unique_ptr<FILE, decltype(&pclose)> pipe(popen(cmd.c_str(), "r"),
                                                pclose);
  if (!pipe) {
    throw std::runtime_error("popen() failed");
  }

  while (fgets(buffer.data(), buffer.size(), pipe.get()) != nullptr) {
    result += buffer.data();
  }
  return result;
}

// Read a whole file using raw syscalls
static std::string read_file(const std::string &path) {
  int fd = open(path.c_str(), O_RDONLY);
  if (fd < 0)
    return {};
  std::string data;
  char buf[4096];
  ssize_t n;
  while ((n = read(fd, buf, sizeof(buf))) > 0)
    data.append(buf, n);
  close(fd);
  return data;
}

class ProcessHandler {
private:
  uintptr_t readBaseAddress() {
    // Path of the executable
    char exe[PATH_MAX];
    std::string link = "/proc/" + std::to_string(_pid) + "/exe";
    ssize_t len = readlink(link.c_str(), exe, sizeof(exe) - 1);
    if (len < 0)
      return 0;
    exe[len] = '\0';

    // Scan the memory map
    std::istringstream maps(
        read_file("/proc/" + std::to_string(_pid) + "/maps"));
    std::string line;
    while (std::getline(maps, line)) {
      // Mapping lines end with the file path
      if (line.find(exe) != std::string::npos) {
        return std::strtoull(line.c_str(), nullptr, 16); // start of range
      }
    }
    return 0;
  }

public:
  int _pid;
  unordered_map<std::string, long> _offsets_map = {{"base", 0}, {"ammo", 47}};

  ProcessHandler(const std::string process_name) {
    const std::string command = "pgrep " + process_name;
    std::string pid = exec(command);
    if (pid.empty())
      throw new std::runtime_error("PID returned 0\n");
    _pid = atoi(pid.c_str());

    // read base address
    _offsets_map.at("base") = readBaseAddress();
    if (!_offsets_map.at("base"))
      throw new std::runtime_error("Couldnt read base address\n");
  }
};
int main(int argc, char *argv[]) {
  ProcessHandler *phandler = new ProcessHandler("native_client");
  cout << phandler->_pid << "\n";

  return 0;
}
