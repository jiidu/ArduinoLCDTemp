// Shows the temperatures sent by sendTemp.py on an LCD screen.

#include <LiquidCrystal.h>

const long BAUD_RATE = 9600;  // Must match BAUD_RATE in sendTemp.py

const int LCD_COLUMNS = 16;
const int LCD_ROWS = 2;
const int TITLE_ROW = 0;
const int TEMPERATURE_ROW = 1;

// sendTemp.py sends every 5 seconds, so this allows two missed messages.
const unsigned long NO_DATA_TIMEOUT_MS = 15000;

// Pins of the DFRobot LCD Shield: RS, E, D4, D5, D6, D7
LiquidCrystal lcd(8, 9, 4, 5, 6, 7);

unsigned long lastMessageTime = 0;
bool showingNoData = false;

void showText(const String &text) {
  lcd.clear();
  lcd.setCursor(0, TITLE_ROW);
  lcd.print("ArduinoLCDTemp");
  lcd.setCursor(0, TEMPERATURE_ROW);
  lcd.print(text);
}

void showNoData() {
  showText("NO DATA");
  showingNoData = true;
}

void setup() {
  Serial.begin(BAUD_RATE);
  lcd.begin(LCD_COLUMNS, LCD_ROWS);
  showNoData();
}

void loop() {
  if (Serial.available()) {
    String temperatures = Serial.readStringUntil('\n');
    temperatures.trim();
    if (temperatures.length() > 0) {
      showText(temperatures);
      showingNoData = false;
      lastMessageTime = millis();
    }
  }

  // Do not leave old temperatures on the screen when the computer stops sending.
  if (!showingNoData && millis() - lastMessageTime > NO_DATA_TIMEOUT_MS) {
    showNoData();
  }
}
