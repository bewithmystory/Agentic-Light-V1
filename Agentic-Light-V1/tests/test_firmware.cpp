#include <cassert>
#include <iostream>
#include "../firmware/AgenticLight/AgenticLight.ino"
void send(char c,int r,int y,int g){
    Serial.input+=c;loop();assert(fake_pins[4]==r&&fake_pins[5]==y&&fake_pins[6]==g);
}
int main(){
 setup();send('?',0,0,0);assert(Serial.output=="AGENTIC-LIGHT 1.0 O\r\n");
 send('R',1,0,0);send('Y',0,1,0);send('G',0,0,1);send('B',0,1,0);
 fake_time=400;loop();assert(!fake_pins[5]);fake_time=800;loop();assert(fake_pins[5]);
 send('X',0,1,0);
 fake_time=91000;loop();assert(!fake_pins[4]&&!fake_pins[5]&&!fake_pins[6]);
 send('G',0,0,1);send('O',0,0,0);
 std::cout<<"PASS: serial identification, R/Y/G/B/O, blinking, invalid byte ignore, watchdog and idle.\n";
}
