#include<iostream>
#include<stdio.h>
#include<algorithm>

using namespace std;

struct Stu{
    int idx;
    long long Time;
}a[10000];

bool Com(struct Stu a,struct Stu b){
    if(a.Time<b.Time)
        return true;
    return false;
}

int main(){

    int n;
    float sum=0;
    int tem=0;
    scanf("%d",&n);
    for(int i=0;i<n;i++){
        scanf("%lld",&a[i].Time);
        a[i].idx=i;
    }
    sort(a,a+n,Com);
    for(int i =0;i<n;i++){
        printf("%d ",a[i].idx+1);
    }
    for(int i=0;i<n;i++){
        tem+=a[i].Time;
        sum+=tem;
    }
    sum=sum/n;
    printf("\n%.2f",sum);
}
