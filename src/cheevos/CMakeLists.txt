# SPDX-License-Identifier: GPL-3.0-or-later
#
# RetroAchievements support, as its own library: keeps dsperate_core and the
# headless frontend free of the network transport, and lets tests link
# frontend translation units one at a time.
#
# Not built: rc_client_raintegration.c (Windows-only authoring toolkit),
# rc_libretro.c (libretro integration).
set(RC_DIR ${CMAKE_CURRENT_SOURCE_DIR}/rcheevos)

# Whole-directory: these translation units reference each other freely
# (trigger -> condset -> condition -> operand -> memref), so a subset would be
# guesswork that breaks on an update.
file(GLOB RC_RUNTIME_SOURCES ${RC_DIR}/src/rcheevos/*.c)

file(GLOB RC_API_SOURCES ${RC_DIR}/src/rapi/*.c)

add_library(dsperate_cheevos STATIC
  cheevos_hash.cpp
  cheevos_memory.cpp
  cheevos_http.cpp
  cheevos_client.cpp
  ${RC_DIR}/src/rc_client.c
  ${RC_API_SOURCES}
  ${RC_RUNTIME_SOURCES}
  ${RC_DIR}/src/rhash/hash.c
  ${RC_DIR}/src/rhash/hash_rom.c
  ${RC_DIR}/src/rhash/md5.c
  ${RC_DIR}/src/rc_util.c
  ${RC_DIR}/src/rc_compat.c
  ${RC_DIR}/src/rc_version.c
)

target_include_directories(dsperate_cheevos
  PUBLIC  ${CMAKE_CURRENT_SOURCE_DIR}/..
  PRIVATE ${RC_DIR}/include ${RC_DIR}/src ${RC_DIR}/src/rhash)

# Disc/encrypted(3DS)/zip hash paths are for consoles we never ask about,
# dropping cdreader.c, aes.c, hash_disc.c, hash_encrypted.c, hash_zip.c.
# RC_HASH_NO_ZIP costs nothing even for zipped ROMs: those reach rcheevos
# already unpacked/mapped through our own RomSource (see cheevos_hash.cpp).
target_compile_definitions(dsperate_cheevos PRIVATE
  RC_HASH_NO_DISC RC_HASH_NO_ENCRYPTED RC_HASH_NO_ZIP RC_DISABLE_LUA)
target_include_directories(dsperate_cheevos PRIVATE ${RC_DIR}/src/rapi)

# User-Agent version DSperate reports (load-bearing, see cheevos_memory.h).
# In this fork: the DSperate release it is based on. Its own tags count from
# v1.0.0 and would be taken for a DSperate that old. Move it with each merge.
set(DSPERATE_CHEEVOS_VERSION "" CACHE STRING "Version DSperate reports to RetroAchievements (default: the DSperate release this is based on)")
if(NOT DSPERATE_CHEEVOS_VERSION)
  set(DSPERATE_CHEEVOS_VERSION "4.6.0")
endif()
message(STATUS "DSperate: RetroAchievements client version ${DSPERATE_CHEEVOS_VERSION}")
target_compile_definitions(dsperate_cheevos PRIVATE
  DSPERATE_CHEEVOS_VERSION="${DSPERATE_CHEEVOS_VERSION}")

# dsperate_core knows nothing about achievements; the dependency runs this way.
target_link_libraries(dsperate_cheevos PUBLIC dsperate_core ${CMAKE_DL_LIBS})
