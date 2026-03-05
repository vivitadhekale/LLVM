#include <iostream>
#include <vector>
#include <string>

namespace Finance {

template <typename T>
class Account {
protected:
    T balance;

    void logTransaction(T amount) {
        std::cout << "Transaction: " << amount << std::endl;
    }

public:
    Account(T initial) : balance(initial) {}

    virtual void deposit(T amount) {
        balance += amount;
        logTransaction(amount);   // FUNCTION CALL
    }

    virtual ~Account() {}  // Virtual destructor for proper cleanup


class SavingsAccount : public Account<double> {
private:
    double interestRate;

    double calculateInterest() {
        return this->getBalance() * interestRate;   // METHOD CALL
    }

public:
    SavingsAccount(double initial, double rate)
        : Account<double>(initial), interestRate(rate) {}

    void applyInterest() {
        double interest = calculateInterest();  // FUNCTION CALL
        deposit(interest);                      // BASE CLASS CALL
    }
};

int calculateBonus(int base, int multiplier) {
    return base * multiplier;
}

void processYearEnd(SavingsAccount& acc) {
    acc.applyInterest();                  // METHOD CALL
    int bonus = calculateBonus(100, 2);   // FUNCTION CALL
    std::cout << bonus << std::endl;
}

} // namespace Finance