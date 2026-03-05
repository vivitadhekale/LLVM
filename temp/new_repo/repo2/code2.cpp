#include <iostream>
#include <map>
#include <memory>

namespace HR {

class Employee {
protected:
    std::string name;
    int id;

    void printInfo() const {
        std::cout << name << " (" << id << ")" << std::endl;
    }

public:
    Employee(std::string n, int i) : name(n), id(i) {}

    virtual double calculateSalary() const {
        printInfo();     // METHOD CALL
        return 0.0;
    }
};

class Manager : public Employee {
private:
    double bonus;

    double computeBonus() const {
        return bonus * 10;
    }

public:
    Manager(std::string n, int i, double b)
        : Employee(n, i), bonus(b) {}

    double calculateSalary() const override {
        double salary = computeBonus();   // FUNCTION CALL
        printInfo();                      // BASE CLASS CALL
        return salary;
    }
};

template <typename T>
T multiply(T a, T b) {
    return a * b;
}

void payrollProcess() {
    Manager mgr("Alice", 101, 5000);
    double salary = mgr.calculateSalary();   // METHOD CALL
    int result = multiply<int>(2, 3);        // TEMPLATE FUNCTION CALL
    std::cout << result << std::endl;
}

} // namespace HR