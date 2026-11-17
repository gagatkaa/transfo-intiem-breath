// Pad test: 4 buttons on Pro Micro, sends state over USB serial
const int PAD_PINS[4] = {2, 3, 4, 5};
int lastState[4];

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 4; i++) {
    pinMode(PAD_PINS[i], INPUT_PULLUP);
    lastState[i] = HIGH;
  }
}

void loop() {
  for (int i = 0; i < 4; i++) {
    int state = digitalRead(PAD_PINS[i]);
    if (state != lastState[i]) {
      delay(20);                             
      state = digitalRead(PAD_PINS[i]);
      if (state != lastState[i]) {
        lastState[i] = state;
        Serial.print("PAD");
        Serial.print(i + 1);
        Serial.print(":");
        Serial.println(state == LOW ? 1 : 0); 
      }
    }
  }
}