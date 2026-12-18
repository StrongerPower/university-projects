//
//  main.cpp
//  实验三
//
//

#include <iostream>
#include <vector>
#include <string>

// 基类：员工
class Employee {
protected:
    std::string name;
    int id;
    int age;
    std::string gender;
    double salary;

public:
    Employee(const std::string& name, int id, int age, const std::string& gender)
        : name(name), id(id), age(age), gender(gender), salary(0) {}

    virtual double getPay() = 0;
    virtual void print() const {
        std::cout << "Name: " << name << ", ID: " << id << ", Age: " << age << ", Gender: " << gender;
    }

    virtual ~Employee() {}
};

// 派生类：老板
class Boss : public Employee {
private:
    double annualSalary;

public:
    Boss(const std::string& name, int id, int age, const std::string& gender, double annualSalary)
        : Employee(name, id, age, gender), annualSalary(annualSalary) {}

    double getPay() override {
        salary = annualSalary / 12; // 按月支付
        return salary;
    }

    void print() const override {
        Employee::print();
        std::cout << ", Monthly Salary: " << salary << std::endl;
    }
};

// 派生类：雇员
class RegularEmployee : public Employee {
private:
    double baseSalary;
    double bonus;

public:
    RegularEmployee(const std::string& name, int id, int age, const std::string& gender, double baseSalary, double bonus)
        : Employee(name, id, age, gender), baseSalary(baseSalary), bonus(bonus) {}

    double getPay() override {
        salary = baseSalary + bonus;
        return salary;
    }

    void print() const override {
        Employee::print();
        std::cout << ", Monthly Salary: " << salary << std::endl;
    }
};

// 派生类：小时工
class HourlyWorker : public Employee {
private:
    int hoursWorked;
    double hourlyRate;

public:
    HourlyWorker(const std::string& name, int id, int age, const std::string& gender, int hoursWorked, double hourlyRate)
        : Employee(name, id, age, gender), hoursWorked(hoursWorked), hourlyRate(hourlyRate) {}

    double getPay() override {
        salary = hoursWorked * hourlyRate;
        return salary;
    }

    void print() const override {
        Employee::print();
        std::cout << ", Monthly Salary: " << salary << std::endl;
    }
};

// 派生类：营销人员
class CommWorker : public Employee {
private:
    double baseSalary;
    double salesProfit;

public:
    CommWorker(const std::string& name, int id, int age, const std::string& gender, double baseSalary, double salesProfit)
        : Employee(name, id, age, gender), baseSalary(baseSalary), salesProfit(salesProfit) {}

    double getPay() override {
        salary = baseSalary + salesProfit * 0.05;
        return salary;
    }

    void print() const override {
        Employee::print();
        std::cout << ", Monthly Salary: " << salary << std::endl;
    }
};

// 报表类
class Report {
private:
    std::vector<Employee*> employees;

public:
    void add(Employee* employee) {
        employees.push_back(employee);
    }

    void print() const {
        for (const auto& employee : employees) {
            employee->print();
            std::cout << ", Monthly Pay: " << employee->getPay() << std::endl;
        }
    }

    ~Report() {
        for (auto& employee : employees) {
            delete employee;
        }
    }
};

// 三角形类
class Triangle {
private:
    double a, b, c;

public:
    Triangle(double a, double b, double c) : a(a), b(b), c(c) {}

    double getArea() const {
        double s = (a + b + c) / 2;
        return std::sqrt(s * (s - a) * (s - b) * (s - c));
    }

    // 重载运算符+
    Triangle operator+(const Triangle& other) const {
        return Triangle(a, b, c); // This doesn't accumulate areas but keeps the same triangle.
    }

    // 重载运算符<<
    friend std::ostream& operator<<(std::ostream& os, const Triangle& triangle) {
        os << "Area: " << triangle.getArea();
        return os;
    }
};

int main() {
    // 测试员工类和报表类
    Report report;
    report.add(new Boss("Alice", 1, 45, "Female", 150000));
    report.add(new RegularEmployee("Bob", 2, 30, "Male", 5000, 1000));
    report.add(new HourlyWorker("Charlie", 3, 25, "Male", 160, 20));
    report.add(new CommWorker("Daisy", 4, 28, "Female", 4000, 20000));

    report.print();

    // 测试三角形类
    Triangle t1(3, 4, 5);
    Triangle t2(6, 8, 10);
    std::cout << t1 << std::endl;
    std::cout << t2 << std::endl;

    return 0;
}
