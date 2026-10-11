#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
/* Reads specified file in binary
 * @param path: path to file
 *
 * @pre: EXISTS(path) && SIZE(file) > 0 &&
 * NOT_OPEN(file)
 * @post: RETURN(vector<byte> buff)
 * @except: runtime_error when @pre not met, or read fails
 */
std::vector<std::byte> read_file(std::filesystem::path &path) {
  std::ifstream fs(path, std::ios::binary | std::ios::ate);
  if (!fs)
    throw new std::runtime_error("File not found or couldn't be opened\n");
  const std::streamsize sz = fs.tellg();
  fs.seekg(0, std::ios::beg);

  // prepare output buffer
  std::vector<std::byte> buff{};
  buff.resize(static_cast<size_t>(sz));

  // perform read operation
  if (sz > 0 && !fs.read(reinterpret_cast<char *>(buff.data()), sz))
    throw std::runtime_error("Couldn't read file");
  // @post
  return buff;
}

/* Calculates shannon entropy in bits
 * @param data: vector<byte>, data that's entropy is to be calculated
 *
 * @pre: SIZE(data) != 0
 * @post: RETURN(entropy) && 0.0 < entropy < 8.0
 * @except: runtime_error when !@pre || entropy < 0
 */
double calc_shannon_entropy(std::vector<std::byte> &data) {
  if (data.empty())
    throw new std::runtime_error("Data length is 0!\n");

  // define variables
  double entropy = 0.0f;
  std::array<std::size_t, 256> freq{};

  for (auto byte : data) {
    ++freq[std::to_integer<unsigned>(byte)];
  }

  // calculate entropy
  const double sz = static_cast<double>(data.size());
  for (auto count : freq) {
    if (count == 0)
      continue;
    double p_i = static_cast<double>(count) / sz;
    entropy -= p_i * std::log2(p_i);
  }
  if (entropy < 0)
    throw new std::runtime_error("Entropy < 0? Something went wrong\n");
  // @post
  return entropy;
}

/* Calculates shannon entropy of a given file
 *
 * @pre: argv[1] filepath must be valid
 * @param: argv[1] path of file to be read
 * @post: not 0 when error
 * @except: runtime_error when !EXISTS(file_path)
 */
int main(int argc, char *argv[]) {
  if (argc < 2) {
    std::cout << "Calculates shannon entropy of a file: 0.0/8.0 bits\nUsage: "
              << argv[0] << " <filepath>\n";
    return -1;
  }
  std::filesystem::path fp(argv[1]);
  if (!std::filesystem::exists(fp)) {
    throw new std::runtime_error("File doesn't exists!\n");
    return -1;
  }
  // do the thing
  std::vector<std::byte> data = read_file(fp);
  float entropy = calc_shannon_entropy(data);
  std::cout << entropy << std::endl;
  return 0;
}
