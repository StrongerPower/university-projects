#include <iostream>
#include <string>
using namespace std;
// ===== 抽象产品 =====
class Food {
public:
    virtual string getName() = 0;
    virtual double getPrice() = 0;
    void showInfo() {
        cout << "菜品：" << getName() << "，价格：" << getPrice() << " 元" << endl;
    }
    virtual ~Food() {}
};
// ===== 具体产品 =====
class ChineseFood : public Food {
public:
    string getName() override {
        return "红烧肉";
    }
    double getPrice() override {
        return 25.0;
    }
};
class WesternFood : public Food {
public:
    string getName() override {
        return "牛排";
    }
    double getPrice() override {
        return 48.0;
    }
};
class DessertFood : public Food {
public:
    string getName() override {
        return "蛋糕";
    }
    double getPrice() override {
        return 18.0;
    }
};
// ===== 抽象工厂 =====
class FoodFactory {
public:
    virtual Food* createFood(string type) = 0;
    virtual ~FoodFactory() {}
};
// ===== 具体工厂 =====
class ConcreteFoodFactory : public FoodFactory {
public:
    Food* createFood(string type) override {
        if (type == "chinese") return new ChineseFood();
        else if (type == "western") return new WesternFood();
        else if (type == "dessert") return new DessertFood();
        else return nullptr;
    }
};
// ===== 客户端测试 =====
int main() {
    FoodFactory* factory = new ConcreteFoodFactory();
    Food* food1 = factory->createFood("chinese");
    food1->showInfo();
    Food* food2 = factory->createFood("western");
    food2->showInfo();
    Food* food3 = factory->createFood("dessert");
    food3->showInfo();
    delete food1;
    delete food2;
    delete food3;
    delete factory;
    return 0;
}
