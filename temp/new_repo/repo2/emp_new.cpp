#include <iostream>
#include <string>

namespace HR {

class Employee {
protected:
    std::string name;
    int id;

public:
    Employee(std::string name, int id)
        : name(name), id(id) {}

    // 🔥 CHANGE 1: return type changed (double → float)
    virtual float calculateSalary() const {
        return 5000.0f;
    }

    // 🔥 CHANGE 2: removed const
    void printInfo() {
        std::cout << "Employee: " << name << " (ID: " << id << ")" << std::endl;
    }
};

class Manager : public Employee {
private:
    double bonus;

public:
    Manager(std::string name, int id, double bonus)
        : Employee(name, id), bonus(bonus) {}

    // 🔥 CHANGE 3: removed const
    float calculateSalary() override {
        return Employee::calculateSalary() + bonus + 500;
    }

    // 🔥 CHANGE 4: access modifier changed (public → private)
private:
    void approveBudget() {
        std::cout << "Budget approved with audit." << std::endl;
    }

public:
    // 🔥 CHANGE 5: new method added
    static int getManagerCount() {
        return 42;
    }
};

// 🔥 CHANGE 6: parameter added
void payrollProcess(bool includeBonus) {
    Manager mgr("Alice", 101, 2000);
    float salary = mgr.calculateSalary();

    if (includeBonus) {
        salary += 1000;
    }

    mgr.printInfo();
    std::cout << "Total Salary: " << salary << std::endl;
}

}