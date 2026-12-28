// Agentic Light V1. Independently authored for classic 5V ATmega328P Nano.
#include <Arduino.h>
#if !defined(__AVR_ATmega328P__)
#error Select the classic ATmega328P Arduino Nano
#endif
const byte LED_R=4, LED_Y=5, LED_G=6;
char mode='O';
unsigned long last=0;
void draw(){
  digitalWrite(LED_R,mode=='R');
  digitalWrite(LED_Y,mode=='Y'||(mode=='B'&&((millis()/400UL)%2==0)));
  digitalWrite(LED_G,mode=='G');
}
void setup(){
  pinMode(LED_R,OUTPUT);pinMode(LED_Y,OUTPUT);pinMode(LED_G,OUTPUT);
  draw();Serial.begin(115200);
}
void loop(){
  while(Serial.available()){
    char c=Serial.read();
    if(c=='?'){Serial.print("AGENTIC-LIGHT 1.0 ");Serial.println(mode);}
    else if(c=='R'||c=='Y'||c=='B'||c=='G'||c=='O'){
      mode=c;last=millis();draw();Serial.print("OK ");Serial.println(mode);
    }
  }
  if(mode!='O' && (unsigned long)(millis()-last)>90000UL) mode='O';
  draw();
}
