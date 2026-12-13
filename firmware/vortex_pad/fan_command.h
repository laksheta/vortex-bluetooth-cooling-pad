#pragma once

#include <stddef.h>
#include <string.h>

struct FanCommand {
    enum class Error { None, Format, Range };

    Error error = Error::Format;
    unsigned duty = 0;
    char token[5] = {};
};

inline FanCommand parseFanCommand(const char* data, size_t length) {
    FanCommand command;
    if (length < 5 || length > 20 || memcmp(data, "FAN ", 4) != 0) {
        return command;
    }

    size_t end = 4;
    while (end < length && data[end] != ' ') {
        ++end;
    }
    if (end < length) {
        if (length - end != 5) {
            return command;
        }
        for (size_t i = end + 1; i < length; ++i) {
            const char value = data[i];
            if (!((value >= '0' && value <= '9') || (value >= 'A' && value <= 'F'))) {
                return command;
            }
        }
        memcpy(command.token, data + end + 1, 4);
    }
    if (end == 4) {
        return command;
    }

    for (size_t i = 4; i < end; ++i) {
        const char digit = data[i];
        if (digit < '0' || digit > '9') {
            return command;
        }
        if (command.duty <= 100) {
            command.duty = command.duty * 10 + static_cast<unsigned>(digit - '0');
        }
    }
    command.error = command.duty <= 100 ? FanCommand::Error::None : FanCommand::Error::Range;
    return command;
}
