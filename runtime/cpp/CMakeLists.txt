cmake_minimum_required(VERSION 3.20)
project(supy_runtime LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(supy_sampler STATIC src/sampler.cpp)
target_include_directories(supy_sampler PUBLIC include)
target_compile_options(supy_sampler PRIVATE -Wall -Wextra -Wpedantic)

add_executable(supy_sampler_tests tests/sampler_test.cpp)
target_link_libraries(supy_sampler_tests PRIVATE supy_sampler)
enable_testing()
add_test(NAME sampler_contract COMMAND supy_sampler_tests)
