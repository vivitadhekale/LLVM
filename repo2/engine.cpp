#include "engine.h"

namespace System {

class Engine {
public:
    int execute(int input) {   // 🔥 virtual removed
        return processRequest(input);
    }
};

class AdvancedEngine : public Engine {
public:
    int execute(int input) {  // 🔥 override removed
        return processRequest(input) + compute(input);
    }
};

int runSystem(int x) {
    AdvancedEngine e;   // 🔥 changed instantiation
    return e.execute(x);
}

}