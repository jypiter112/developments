#include <charconv>
#include <cstdio>
#include <iostream>
#include <regex>
#include <string>

#include <array>
#include <filesystem>
#include <format>
#include <fstream>
#include <memory>
#include <stdexcept>
#include <vector>

namespace fs = std::filesystem;
// runtime_error wrapper for fast error messages and logging
class FileIOException : public std::runtime_error {
public:
  FileIOException(const fs::path &path, const std::string &reason)
      : std::runtime_error(
            std::format("File I/O error on '{}': {}", path.string(), reason)) {}
};
class PipeIOException : FileIOException {
public:
  PipeIOException(const std::string &reason)
      : FileIOException("<pipe>", reason) {}
};

/*
 * Safe file reading function
 */
class FileOperation {
private:
  std::string _file_data;
  /*
   * Safe file reading function
   * @pre true
   * @post returns file contents as string, throws FileIOException on failure
   * @except FileIOException if file doesn't exist or read fails
   */
  std::string _readFile(const fs::path &path) {
    if (!fs::exists(path)) {
      throw FileIOException(path, "file doesnt exist");
    }

    auto stream =
        std::make_unique<std::ifstream>(path, std::ios::in | std::ios::binary);

    if (!stream->is_open()) {
      throw FileIOException(path, "unable to open stream");
    }
    // enables exceptions
    stream->exceptions(std::ifstream::badbit);

    std::string contents{};
    try {
      const auto sz = fs::file_size(path);
      contents.resize(sz);
      stream->read(contents.data(), static_cast<std::streamsize>(sz));
    } catch (const std::ios_base::failure &e) {
      throw FileIOException(path, std::format("read failed {}", e.what()));
    }
    return contents;
  }
  /*
   * Safe file writing
   * @pre true
   * @post writes data to file, throws FileIOException on failure
   * @except FileIOException if file doesn't exist or write fails
   */
  void _writeFile(const fs::path &path, const std::string &data) {
    if (!fs::exists(path)) {
      throw FileIOException(path, "file doesnt exist");
    }
    auto stream =
        std::make_unique<std::ofstream>(path, std::ios::out | std::ios::binary);
    if (!stream->is_open()) {
      throw FileIOException(path, "unable to open stream");
    }
    stream->exceptions(std::ofstream::badbit);
    try {
      const auto sz = fs::file_size(path);
      stream->write(data.data(), static_cast<std::streamsize>(sz));
    } catch (const std::ios_base::failure &e) {
      throw FileIOException(path, std::format("write failed {}", e.what()));
    }
  }

public:
  FileOperation(const fs::path &path) : _file_data(_readFile(path)) {}
  std::string getData() const { return _file_data; }
  fs::path getFullPath() const {
    return fs::absolute(fs::path(_file_data)).string();
  }
  bool isEmpty() const { return _file_data.empty(); }
  bool reReadFile(const fs::path &path) { _file_data = _readFile(path); };
  bool writeFile(const fs::path &path, const std::string &data) {
    _writeFile(path, data);
    return true;
  };
};
class Crypt {
private:
  // Wrap in single quotes so spaces and special characters in the path are safe
  // src: claude use with caution
  static std::string _shellQuote(const std::string &s) {
    std::string out = "'";
    for (char c : s) {
      if (c == '\'')
        out += "'\\''";
      else
        out += c;
    }
    return out + "'";
  }

public:
  std::string _exec(const char *cmd) {
    std::array<char, 128> buffer;
    std::string result;
    std::unique_ptr<FILE, decltype(&pclose)> pipe(popen(cmd, "r"), pclose);
    if (!pipe) {
      throw std::runtime_error("popen() failed!");
    }
    while (fgets(buffer.data(), static_cast<int>(buffer.size()), pipe.get()) !=
           nullptr) {
      result += buffer.data();
    }
    return result;
  }

  std::string xorCrypt(std::string data, const std::string key) {
    if (key.empty()) {
      throw std::invalid_argument("Key cannot be empty");
    }
    for (size_t i = 0; i < data.size(); ++i) {
      data[i] ^= key[i % key.size()];
    }
    return data;
  }
  std::string sha1sum(const std::string fp) {
    std::string cmd = std::format("sha1sum {}", _shellQuote(fp));
    const std::string res = _exec(cmd.c_str());
    return res;
  }
};
int main(int argc, char *argv[]) {

  if (argc < 2) {
    std::cerr << "Usage: " << argv[0] << " <file_path> < opt: key >"
              << std::endl;
    return 1;
  }

  std::string key = "SECRETKEY";
  if (argc > 3) {
    key = argv[3];
  }
  // perform tests
  const fs::path file_path = argv[1];
  const fs::path xor_path = file_path.string() + "_encrypted";
  FileOperation fops(file_path);

  Crypt crypt;
  std::printf("SHA1: %s\n", crypt.sha1sum(file_path).c_str());
  std::string xor_data = crypt.xorCrypt(fops.getData(), key);

  std::printf("XORS SHA1: %s\n", crypt.sha1sum(xor_data).c_str());

  // create new file
  if (!fs::exists(xor_path)) {
    // if exists, nuke file
    std::string cmd = std::format("rm -f {}", xor_path.string());
    std::string ret = crypt._exec(cmd.c_str());
    std::printf("Nuked old file: %s\n", ret.c_str());
  }
  fops.writeFile(xor_path, xor_data);
  std::printf("Wrote encrypted file to: %s\n", xor_path.string().c_str());

  return 0;
}
