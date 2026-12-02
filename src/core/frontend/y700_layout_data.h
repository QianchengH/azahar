// Licensed under GPLv2 or any later version.
// Generated from tools/y700/layout.json.

#pragma once

namespace Layout::Y700 {
inline constexpr unsigned Width = 1600;
inline constexpr unsigned Height = 2560;

struct Aperture {
    unsigned x;
    unsigned y;
    unsigned width;
    unsigned height;
};

inline constexpr Aperture Top{80, 108, 1445, 867};
inline constexpr Aperture Bottom{392, 1256, 816, 612};
} // namespace Layout::Y700
