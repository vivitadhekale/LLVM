#include "engine.h"
#include <iostream>

namespace System {

void logEvent(const std::string& msg) {
    std::cout << msg << std::endl;
}

int validate(int x) {
    return x > 0;
}

int compute(int x) {
    return x * 2;
}

int processRequest(int value) {
    logEvent("Processing...");
    if (!validate(value))
        return -1;

    return compute(value);
}

}