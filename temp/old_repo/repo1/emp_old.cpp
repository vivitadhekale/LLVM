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

    virtual double calculateSalary() const {
        return 5000.0;
    }

    void printInfo() const {
        std::cout << "Name: " << name << ", ID: " << id << std::endl;
    }
};

class Manager : public Employee {
private:
    double bonus;

public:
    Manager(std::string name, int id, double bonus)
        : Employee(name, id), bonus(bonus) {}

    double calculateSalary() const override {
        return Employee::calculateSalary() + bonus;
    }

    void approveBudget() {
        std::cout << "Budget approved." << std::endl;
    }
};

void payrollProcess() {
    Manager mgr("Alice", 101, 2000);
    double salary = mgr.calculateSalary();
    mgr.printInfo();
    std::cout << "Total Salary: " << salary << std::endl;
}

}