#include <iostream>
#include <string>

namespace Core {

class Logger {
protected:   // 🔥 access changed
    void log(const std::string& message) {  // 🔥 removed virtual + const
        std::cout << "[LOG] " << message << std::endl;
    }

public:
    double getLevel() {   // 🔥 return type changed + const removed
        return 2.5;
    }
};

class SecurityManager : public Logger {  // 🔥 inheritance added
public:
    bool authenticate(std::string user) const {  // 🔥 param + const change
        return user == "root";
    }

    int getPermissionLevel() {  // 🔥 const removed
        return 10;
    }

    int getPermissionLevel(int boost) {  // 🔥 overload added
        return 10 + boost;
    }
};

template<typename T, typename U>  // 🔥 template parameter added
class DataProcessor {
public:
    T process(U value) {  // 🔥 signature changed
        return static_cast<T>(value);
    }
};

long calculateHash(long value) {  // 🔥 return + param type changed
    return value * 131;
}

}