cmake_minimum_required(VERSION 3.20)
project(supy_runtime LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(supy_sampler STATIC src/sampler.cpp)
target_include_directories(supy_sampler PUBLIC include)
target_compile_options(supy_sampler PRIVATE -Wall -Wextra -Wpedantic)

add_library(supy_transformer_ops STATIC src/transformer_ops.cpp)
target_include_directories(supy_transformer_ops PUBLIC include)
target_compile_options(supy_transformer_ops PRIVATE -Wall -Wextra -Wpedantic)

add_executable(supy_sampler_tests tests/sampler_test.cpp)
target_link_libraries(supy_sampler_tests PRIVATE supy_sampler)
target_compile_options(supy_sampler_tests PRIVATE -UNDEBUG)

add_executable(supy_transformer_ops_tests tests/transformer_ops_test.cpp)
target_link_libraries(supy_transformer_ops_tests PRIVATE supy_transformer_ops)
target_compile_options(supy_transformer_ops_tests PRIVATE -UNDEBUG)

enable_testing()
add_test(NAME sampler_contract COMMAND supy_sampler_tests)
add_test(NAME transformer_ops_contract COMMAND supy_transformer_ops_tests)
