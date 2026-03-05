#include "engine.h"
#include <iostream>

namespace System {

void logEvent(const std::string& msg, int level) {   // 🔥 signature changed
    std::cout << "[Level " << level << "] " << msg << std::endl;
}

bool validate(int x) {   // 🔥 return type changed
    return x > 10;
}

int compute(int x, int multiplier) {  // 🔥 new parameter
    return x * multiplier;
}

int compute(int x) {  // 🔥 overload added
    return x * 3;
}

int processRequest(int value) {
    logEvent("Processing...", 1);
    if (!validate(value))
        return -1;

    return compute(value, 5);
}

}