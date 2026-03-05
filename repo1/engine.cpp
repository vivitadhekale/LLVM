#include "engine.h"

namespace System {

class Engine {
public:
    virtual int execute(int input) {
        return processRequest(input);
    }
};

class AdvancedEngine : public Engine {
public:
    int execute(int input) override {
        return processRequest(input) + 10;
    }
};

int runSystem(int x) {
    Engine e;
    return e.execute(x);
}

}