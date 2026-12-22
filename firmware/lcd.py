"""
Waveshare Pico-LCD-1.44 (ST7735S) status display for GPS Tracker.
Uses SPI1 / GP8-GP13. Does not use the four onboard buttons.
MicroPython / Raspberry Pi Pico 2 WH.
"""
import time
import framebuf
from machine import Pin, SPI, PWM

LCD_DC = 8
LCD_CS = 9
LCD_SCK = 10
LCD_MOSI = 11
LCD_RST = 12
LCD_BL = 13


class LCD_1inch44(framebuf.FrameBuffer):
    def __init__(self):
        self.width = 128
        self.height = 128
        self.cs = Pin(LCD_CS, Pin.OUT)
        self.rst = Pin(LCD_RST, Pin.OUT)
        self.cs(1)
        self.spi = SPI(1)
        self.spi = SPI(1, 1000_000)
        self.spi = SPI(1, 10000_000, polarity=0, phase=0,
                       sck=Pin(LCD_SCK), mosi=Pin(LCD_MOSI), miso=None)
        self.dc = Pin(LCD_DC, Pin.OUT)
        self.dc(1)
        self.buffer = bytearray(self.height * self.width * 2)
        super().__init__(self.buffer, self.width, self.height, framebuf.RGB565)
        self.WHITE = 0xFFFF
        self.BLACK = 0x0000
        self.GREEN = 0x001F
        self.RED = 0xF800
        self.BLUE = 0x07E0
        self.GBLUE = 0x07FF
        self.YELLOW = 0xFFE0
        self.CYAN = self.GBLUE
        self.GRAY = 0x8410
        self.init_display()

    def write_cmd(self, cmd):
        self.cs(1)
        self.dc(0)
        self.cs(0)
        self.spi.write(bytearray([cmd]))
        self.cs(1)

    def write_data(self, buf):
        self.cs(1)
        self.dc(1)
        self.cs(0)
        self.spi.write(bytearray([buf]))
        self.cs(1)

    def init_display(self):
        self.rst(1)
        self.rst(0)
        self.rst(1)
        self.write_cmd(0x36)
        self.write_data(0x70)
        self.write_cmd(0x3A)
        self.write_data(0x05)
        self.write_cmd(0xB1)
        for value in (0x01, 0x2C, 0x2D): self.write_data(value)
        self.write_cmd(0xB2)
        for value in (0x01, 0x2C, 0x2D): self.write_data(value)
        self.write_cmd(0xB3)
        for value in (0x01, 0x2C, 0x2D, 0x01, 0x2C, 0x2D): self.write_data(value)
        self.write_cmd(0xB4)
        self.write_data(0x07)
        self.write_cmd(0xC0)
        for value in (0xA2, 0x02, 0x84): self.write_data(value)
        self.write_cmd(0xC1)
        self.write_data(0xC5)
        self.write_cmd(0xC2)
        for value in (0x0A, 0x00): self.write_data(value)
        self.write_cmd(0xC3)
        for value in (0x8A, 0x2A): self.write_data(value)
        self.write_cmd(0xC4)
        for value in (0x8A, 0xEE): self.write_data(value)
        self.write_cmd(0xC5)
        self.write_data(0x0E)
        self.write_cmd(0xE0)
        for value in (0x0F, 0x1A, 0x0F, 0x18, 0x2F, 0x28, 0x20, 0x22, 0x1F, 0x1B, 0x23, 0x37, 0x00, 0x07, 0x02, 0x10):
            self.write_data(value)
        self.write_cmd(0xE1)
        for value in (0x0F, 0x1B, 0x0F, 0x17, 0x33, 0x2C, 0x29, 0x2E, 0x30, 0x30, 0x39, 0x3F, 0x00, 0x07, 0x03, 0x10):
            self.write_data(value)
        self.write_cmd(0xF0)
        self.write_data(0x01)
        self.write_cmd(0xF6)
        self.write_data(0x00)
        self.write_cmd(0x11)
        self.write_cmd(0x29)

    def show(self):
        self.write_cmd(0x2A)
        for value in (0x00, 0x01, 0x00, 0x80): self.write_data(value)
        self.write_cmd(0x2B)
        for value in (0x00, 0x02, 0x00, 0x82): self.write_data(value)
        self.write_cmd(0x2C)
        self.cs(1)
        self.dc(1)
        self.cs(0)
        self.spi.write(self.buffer)
        self.cs(1)


class GPSStatusLCD:
    def __init__(self, backlight=45000, refresh_ms=1000):
        self.backlight = PWM(Pin(LCD_BL))
        self.backlight.freq(1000)
        self.backlight.duty_u16(backlight)
        self.lcd = LCD_1inch44()
        self.refresh_ms = refresh_ms
        self.last_render = None
        self.data_state = "WAITING"
        self._draw_startup()

    def _draw_startup(self):
        d = self.lcd
        d.fill(d.BLACK)
        d.text("GPS TRACKER", 8, 8, d.WHITE)
        d.text("LCD INITIALIZED", 8, 30, d.GREEN)
        d.text("SIM868", 8, 48, d.CYAN)
        d.show()

    @staticmethod
    def _value(mapping, key, default="-"):
        value = mapping.get(key, default) if mapping else default
        return default if value is None or value == "" else str(value)

    @staticmethod
    def _short(value, width):
        value = str(value)
        return value if len(value) <= width else value[:width]

    def update(self, point=None, network_info=None, rtc_now="",
               mqtt_ok=False, data_state=None, force=False):
        now = time.ticks_ms()
        if (not force and self.last_render is not None and
                time.ticks_diff(now, self.last_render) < self.refresh_ms):
            return
        self.last_render = now
        point = point or {}
        network_info = network_info or {}
        d = self.lcd
        d.fill(d.BLACK)
        gps_valid = bool(point.get("valid", False))
        if data_state:
            self.data_state = data_state

        d.text("GPS TRACKER", 2, 1, d.WHITE)
        d.text("MQTT:OK" if mqtt_ok else "MQTT:--", 76, 1,
               d.GREEN if mqtt_ok else d.RED)
        d.hline(0, 11, 128, d.GRAY)
        lat = "{:.6f}".format(point.get("lat", 0.0)) if gps_valid else "--"
        lon = "{:.6f}".format(point.get("lon", 0.0)) if gps_valid else "--"
        d.text("LAT " + self._short(lat, 12), 2, 14,
               d.GREEN if gps_valid else d.YELLOW)
        d.text("LON " + self._short(lon, 12), 2, 25,
               d.GREEN if gps_valid else d.YELLOW)
        alt = "{:.1f}m".format(point.get("alt", 0.0)) if gps_valid else "--"
        d.text("ALT " + self._short(alt, 8), 2, 37, d.WHITE)
        d.text("SAT " + self._short(self._value(point, "sat", "0"), 3), 78, 37, d.WHITE)
        d.text("GPS FIX" if gps_valid else "GPS NO FIX", 2, 49,
               d.GREEN if gps_valid else d.RED)
        mcc = self._value(network_info, "mcc")
        mnc = self._value(network_info, "mnc")
        lac = self._value(network_info, "lac")
        cellid = self._value(network_info, "cellid")
        csq = self._value(network_info, "csq", "0")
        d.hline(0, 60, 128, d.GRAY)
        d.text("MCC/MNC " + mcc + "/" + mnc, 2, 63, d.CYAN)
        d.text("LAC " + self._short(lac, 8), 2, 75, d.WHITE)
        d.text("CELL " + self._short(cellid, 10), 2, 87, d.WHITE)
        d.text("CSQ " + self._short(csq, 3), 83, 87, d.YELLOW)
        clock = "--:--:--"
        if rtc_now and len(rtc_now) >= 19:
            clock = rtc_now[11:19]
        d.hline(0, 99, 128, d.GRAY)
        d.text("UTC " + clock, 2, 102, d.WHITE)
        state = self.data_state
        if state == "SENT": color = d.GREEN
        elif state in ("ERROR", "OFFLINE"): color = d.RED
        elif state == "SENDING": color = d.YELLOW
        else: color = d.CYAN
        d.text("DATA " + self._short(state, 10), 2, 115, color)
        d.show()
