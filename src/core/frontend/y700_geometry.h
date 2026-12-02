// Licensed under GPLv2 or any later version.

#pragma once

#include <algorithm>
#include <cmath>

#include "y700_layout_data.h"

namespace Layout::Y700 {

struct Position {
    unsigned left;
    unsigned top;
    double scale;
};

inline Position Fit(unsigned width, unsigned height) {
    const double scale = std::min(static_cast<double>(width) / Width,
                                  static_cast<double>(height) / Height);
    const auto shell_width = static_cast<unsigned>(std::lround(Width * scale));
    const auto shell_height = static_cast<unsigned>(std::lround(Height * scale));
    return {(width - shell_width) / 2, (height - shell_height) / 2, scale};
}

inline Aperture Place(Aperture aperture, const Position& position) {
    const auto scaled = [&position](unsigned value) {
        return static_cast<unsigned>(std::lround(value * position.scale));
    };
    const unsigned x = scaled(aperture.x);
    const unsigned y = scaled(aperture.y);
    return {position.left + x, position.top + y,
            scaled(aperture.x + aperture.width) - x,
            scaled(aperture.y + aperture.height) - y};
}
} // namespace Layout::Y700
