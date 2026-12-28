#pragma once
#include <string>
using byte = unsigned char;
#define OUTPUT 1
unsigned long fake_time=0;
int fake_pins[14]={};
void pinMode(byte,int){}
void digitalWrite(byte p,bool x){fake_pins[p]=x;}
unsigned long millis(){return fake_time;}
struct TestSerial{
  std::string input,output;
  void begin(int){}
  bool available(){return !input.empty();}
  char read(){char x=input.front();input.erase(0,1);return x;}
  void print(const char* x){output+=x;}
  void println(char c){output+=c;output+="\r\n";}
} Serial;
