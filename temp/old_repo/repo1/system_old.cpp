#include <iostream>
#include <string>

namespace Core {

class Logger {
public:
    virtual void log(const std::string& message) const {
        std::cout << message << std::endl;
    }

    int getLevel() const {
        return 1;
    }
};

class SecurityManager {
public:
    virtual bool authenticate(const std::string& user) {
        return user == "admin";
    }

    virtual int getPermissionLevel() const {
        return 5;
    }
};

template<typename T>
class DataProcessor {
public:
    T process(T value) {
        return value * 2;
    }
};

int calculateHash(int value) {
    return value * 31;
}

}