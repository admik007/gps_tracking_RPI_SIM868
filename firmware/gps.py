import machine
import time
import modem
from trackpoint import create


class GPS:
    """SIM868 GNSS reader using the modem's existing UART0."""

    NMEA_STALE_MS = 15000
    RTC_SYNC_INTERVAL_MS = 60 * 60 * 1000

    def __init__(self):
        self.point = create()
        self.last_rtc_sync_ticks = None
        self.last_fix_ticks = None
        self.last_gga = None
        self.last_rmc = None
        self.last_nmea_epoch = None
        self.started = False

    def start(self):
        try:
            response = modem.send_at_get_response("AT+CGNSPWR=1", "OK", 5000)
            text = response.decode("utf-8", "ignore")
            if "OK" not in text:
                print("SIM868 GNSS power-on failed:", text)
                return False

            # CGNSINF is unreliable on the installed SIM868 GNSS firmware.
            # Enable the continuous NMEA stream and parse GGA/RMC directly.
            nmea_response = modem.send_at_get_response(
                "AT+CGNSTST=1", "OK", 5000
            )
            nmea_text = nmea_response.decode("utf-8", "ignore")
            if "OK" not in nmea_text:
                print("SIM868 NMEA stream could not be enabled:", nmea_text)
                return False

            self.started = True
            print("SIM868 GNSS enabled; continuous NMEA stream active")
            return True
        except Exception as e:
            print("SIM868 GNSS start error:", e)
            return False

    def rtc_datetime(self):
        try:
            dt = machine.RTC().datetime()
            year, month, day = dt[0], dt[1], dt[2]
            hour, minute, second = dt[4], dt[5], dt[6]
            if year < 2022 or not (1 <= month <= 12):
                return ""
            if not (1 <= day <= 31 and 0 <= hour <= 23):
                return ""
            if not (0 <= minute <= 59 and 0 <= second <= 59):
                return ""
            return "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(
                year, month, day, hour, minute, second
            )
        except Exception as e:
            print("RTC datetime error:", e)
            return ""

    def gps_datetime(self):
        return self.rtc_datetime()

    def rtc_fields(self):
        try:
            dt = machine.RTC().datetime()
            if not self.rtc_datetime():
                return "", ""
            date = "{:02d}{:02d}{:02d}".format(dt[2], dt[1], dt[0] % 100)
            ts = "{:02d}{:02d}{:02d}.000".format(dt[4], dt[5], dt[6])
            return date, ts
        except Exception as e:
            print("RTC fields error:", e)
            return "", ""

    def read(self):
        if not self.started:
            return self.point

        # UART is shared with AT commands and TCP. modem.py captures NMEA
        # from every UART read; drain any bytes not consumed by those routines.
        try:
            modem.poll_uart()
            nmea_data = modem.take_nmea_data()
            if nmea_data:
                self._process_nmea(nmea_data.decode("utf-8", "ignore"))
        except Exception as e:
            print("SIM868 NMEA read error:", e)

        # Keep the last known fix through short UART/poll timing gaps.
        # Only mark it unavailable when no new valid fix arrives for 15 s.
        if (self.last_fix_ticks is None or
                time.ticks_diff(time.ticks_ms(), self.last_fix_ticks) >
                self.NMEA_STALE_MS):
            self.point["valid"] = False

        return self.point

    def _process_nmea(self, text):
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line.startswith("$") or "," not in line:
                continue
            fields = line.split(",")
            sentence = fields[0][-3:]
            if sentence == "GGA" and len(fields) >= 10:
                self.last_gga = fields
            elif sentence == "RMC" and len(fields) >= 10:
                self.last_rmc = fields

        # GGA and RMC may arrive in separate UART reads. Retain the latest
        # sentence of each type and process them once their UTC seconds match.
        if self.last_gga is None or self.last_rmc is None:
            return
        gga_time = self.last_gga[1]
        rmc_time = self.last_rmc[1]
        if not gga_time or not rmc_time or gga_time[:6] != rmc_time[:6]:
            return

        epoch = gga_time[:6]
        if epoch == self.last_nmea_epoch:
            return

        self.last_nmea_epoch = epoch

        # Explicit no-fix reports are authoritative. For malformed or
        # incomplete data, keep the previous fix until the stale timeout.
        gga_quality = self.last_gga[6].strip()
        rmc_status = self.last_rmc[2].strip()
        if gga_quality == "0" or rmc_status == "V":
            self.point["valid"] = False
            return

        # Join the two NMEA sentences with a real newline so splitlines()
        # in parse_nmea() can process both sentences independently.
        nmea_text = (
            "$GPGGA," + ",".join(self.last_gga[1:]) +
            "\n$GPRMC," + ",".join(self.last_rmc[1:])
        )
        self.parse_nmea(nmea_text)

    def parse_cgnsinf(self, response):
        for line in response.splitlines():
            line = line.strip()
            if not line.startswith("+CGNSINF:"):
                continue
            fields = line.split(":", 1)[1].strip().split(",")
            if len(fields) < 8:
                self.point["valid"] = False
                return
            fix_valid = fields[1].strip() == "1"
            stamp = fields[2].strip()
            stamp_valid = (len(stamp) >= 14 and stamp[:14].isdigit()
                           and 2022 <= int(stamp[:4]) <= 2099)
            if stamp_valid:
                self.point["date"] = stamp[6:8] + stamp[4:6] + stamp[2:4]
                self.point["ts"] = stamp[8:14] + ".000"
                self.sync_rtc(stamp[:14])
            self.point["valid"] = fix_valid
            if not fix_valid:
                return
            try:
                lat = float(fields[3])
                lon = float(fields[4])
                if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                    self.point["valid"] = False
                    return
                self.point["lat"] = round(lat, 6)
                self.point["lon"] = round(lon, 6)
                self.point["alt"] = float(fields[5]) if fields[5] else 0.0
                self.point["spd"] = round(float(fields[6])) if fields[6] else 0
                self.point["dir"] = round(float(fields[7])) if fields[7] else 0
                if len(fields) > 15 and fields[15]:
                    self.point["sat"] = int(float(fields[15]))
            except (ValueError, IndexError) as e:
                print("CGNSINF parse error:", e)
                self.point["valid"] = False
            return
        self.point["valid"] = False

    @staticmethod
    def nmea_coordinate(value, hemisphere, degree_digits):
        if not value or hemisphere not in ("N", "S", "E", "W"):
            raise ValueError("invalid NMEA coordinate")
        degrees = int(value[:degree_digits])
        minutes = float(value[degree_digits:])
        result = degrees + minutes / 60.0
        if hemisphere in ("S", "W"):
            result = -result
        limit = 90 if hemisphere in ("N", "S") else 180
        if not (0 <= degrees <= limit and 0 <= minutes < 60 and abs(result) <= limit):
            raise ValueError("NMEA coordinate out of range")
        return result

    def parse_nmea(self, response):
        gga = None
        rmc = None
        for raw_line in response.splitlines():
            line = raw_line.strip()
            if not line.startswith("$") or "," not in line:
                continue
            fields = line.split(",")
            sentence = fields[0][-3:]
            if sentence == "GGA" and len(fields) >= 10:
                gga = fields
            elif sentence == "RMC" and len(fields) >= 10:
                rmc = fields

        # Require valid GGA quality and active RMC status at the same UTC second.
        if gga is None or rmc is None or rmc[2] != "A":
            return False
        if not gga[6].isdigit() or int(gga[6]) <= 0:
            return False
        if not gga[1] or not rmc[1] or gga[1][:6] != rmc[1][:6]:
            return False
        if len(rmc[9]) != 6 or not rmc[9].isdigit():
            return False

        try:
            lat = self.nmea_coordinate(gga[2], gga[3], 2)
            lon = self.nmea_coordinate(gga[4], gga[5], 3)
            if lat == 0.0 and lon == 0.0:
                return False

            altitude = float(gga[9]) if gga[9] else 0.0
            satellites = int(gga[7]) if gga[7].isdigit() else 0
            speed = float(rmc[7]) * 1.852 if rmc[7] else 0.0
            course = float(rmc[8]) if rmc[8] else 0.0

            day, month = int(rmc[9][:2]), int(rmc[9][2:4])
            yy = int(rmc[9][4:6])
            year = 2000 + yy if yy < 80 else 1900 + yy
            hour = int(rmc[1][:2])
            minute = int(rmc[1][2:4])
            second = int(rmc[1][4:6])
            if not (2022 <= year <= 2099 and 1 <= month <= 12 and 1 <= day <= 31
                    and 0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
                return False

            stamp = "{:04d}{:02d}{:02d}{:02d}{:02d}{:02d}".format(
                year, month, day, hour, minute, second)
            self.point["date"] = "{:02d}{:02d}{:02d}".format(day, month, year % 100)
            self.point["ts"] = "{:02d}{:02d}{:02d}.000".format(hour, minute, second)
            self.point["lat"] = round(lat, 6)
            self.point["lon"] = round(lon, 6)
            self.point["alt"] = altitude
            self.point["spd"] = round(speed)
            self.point["dir"] = round(course)
            self.point["sat"] = satellites
            self.point["valid"] = True
            self.last_fix_ticks = time.ticks_ms()
            self.sync_rtc(stamp)
            print("GPS fix from NMEA:", self.point)
            return True
        except (ValueError, IndexError) as e:
            print("NMEA parse error:", e)
            return False

    def sync_rtc(self, stamp):
        if len(stamp) < 14 or not stamp[:14].isdigit():
            return False
        try:
            year = int(stamp[0:4])
            month = int(stamp[4:6])
            day = int(stamp[6:8])
            hour = int(stamp[8:10])
            minute = int(stamp[10:12])
            second = int(stamp[12:14])
            if year < 2022 or year > 2099:
                return False
            if not (1 <= month <= 12 and 1 <= day <= 31):
                return False
            if not (0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
                return False

            now = time.ticks_ms()
            rtc = machine.RTC()
            rtc_time = rtc.datetime()
            rtc_valid = rtc_time[0] >= 2022
            due = (not rtc_valid or self.last_rtc_sync_ticks is None or
                   time.ticks_diff(now, self.last_rtc_sync_ticks) >= self.RTC_SYNC_INTERVAL_MS)
            if not due:
                return False

            gps_tuple = (year, month, day, 0, hour, minute, second, 0)
            if not rtc_valid:
                rtc.datetime(gps_tuple)
                print("RTC initialized from SIM868 GNSS")
                self.last_rtc_sync_ticks = now
                return True

            try:
                gps_seconds = time.mktime((year, month, day, hour, minute, second, 0, 0))
                rtc_seconds = time.mktime((rtc_time[0], rtc_time[1], rtc_time[2],
                                           rtc_time[4], rtc_time[5], rtc_time[6], 0, 0))
                difference = gps_seconds - rtc_seconds
            except Exception:
                difference = 0

            self.last_rtc_sync_ticks = now
            if abs(difference) > 5:
                rtc.datetime(gps_tuple)
                print("RTC corrected from SIM868 GNSS:", difference, "s")
                return True
            return False
        except Exception as e:
            print("SIM868 RTC sync failed:", e)
            return False
