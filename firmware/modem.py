import machine, time, random, utime, config
from machine import WDT, Pin
#####################################################################
#####################  DEFINITION OF FUNCTIONS  #####################
WD = False

TIMEOUT = 5000

MQTT_HOST = config.MQTT_HOST
MQTT_PORT = config.MQTT_PORT

led = machine.Pin("LED", machine.Pin.OUT)

if (WD == True):
 wdt=WDT(timeout=8388)

# WAIT RESPONSE INFO
def wait_resp_info(timeout=TIMEOUT):
 prvmills = utime.ticks_ms()
 info = b""
 while (utime.ticks_ms()-prvmills) < timeout:
  if (WD == True):
   wdt.feed()
  led.toggle()
  if gsm_module.any():
   info = b"".join([info, read_uart(1)])
 return info


def tcp_reconnect():

    print("TCP reconnect")

    # =========================
    # CHECK EXISTING SOCKET
    # =========================
    if tcp_check():
        print("TCP already connected")
        return True

    # =========================
    # RESET IP SESSION
    # =========================
    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # =========================
    # APN
    # =========================
    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # =========================
    # BRING UP GPRS
    # =========================
    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # =========================
    # GET IP
    # =========================
    if not send_at(
        "AT+CIFSR",
        "."
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # =========================
    # OPEN TCP
    # =========================
    cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        cmd,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # =========================
    # VERIFY
    # =========================
    if not tcp_check():
        print("TCP reconnect verification failed")
        return False
    print("TCP restored")
    return True

def tcp_check():
    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )
    try:
        text = response.decode()
    except:
        return False
    if "STATE: CONNECT OK" in text:
        return True
    return False


# SEND AT COMMAND
def send_at(cmd, back, timeout=TIMEOUT):
 t_start = utime.ticks_ms()
 rec_buff = b''
 gsm_module.write((cmd + '\r\n').encode())
 while utime.ticks_diff(utime.ticks_ms(), t_start) < timeout:
  if (WD == True):
   wdt.feed()
  led.toggle()
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    rec_buff += chunk
    # ---------------------------------
    # EXPECTED RESPONSE RECEIVED
    # ---------------------------------
    if back == "" or back in rec_buff.decode():
     print(rec_buff.decode())
     print(
      "[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
       cmd,
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ),
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ) / 1000
      )
     )
     return True

    # ---------------------------------
    # ERROR RESPONSE
    # ---------------------------------
    if (
     b"ERROR" in rec_buff
     or
     b"FAIL" in rec_buff
    ):
     print(rec_buff.decode())
     print(
      "[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
       cmd,
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ),
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ) / 1000
      )
     )

     return False

 # ---------------------------------
 # TIMEOUT
 # ---------------------------------
 print(
  cmd + " TIMEOUT:",
  rec_buff.decode()
 )
 print(
  "[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
   cmd,
   utime.ticks_diff(
    utime.ticks_ms(),
    t_start
   ),
   utime.ticks_diff(
    utime.ticks_ms(),
    t_start
   ) / 1000
  )
 )
 return False



# SEND AT COMMAND AND RETURN RESPONSE INFORMATION
def send_at_get_response(cmd, back, timeout=TIMEOUT):
 t_start = utime.ticks_ms()
 rec_buff = b''
 gsm_module.write((cmd + '\r\n').encode())
 while utime.ticks_diff(utime.ticks_ms(), t_start) < timeout:
  if (WD == True):
   wdt.feed()
  led.toggle()
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    rec_buff += chunk
    text = rec_buff.decode()
    # ---------------------------------
    # EXPECTED RESPONSE RECEIVED
    # ---------------------------------
    if back == "" or back in text:
     print(text)
     print(
      "[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
       cmd,
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ),
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ) / 1000
      )
     )
     return rec_buff

    # ---------------------------------
    # ERROR
    # ---------------------------------
    if (
     b"ERROR" in rec_buff
     or
     b"FAIL" in rec_buff
    ):
     print(text)
     print(
      "[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
       cmd,
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ),
       utime.ticks_diff(
        utime.ticks_ms(),
        t_start
       ) / 1000
      )
     )
     return rec_buff

 # ---------------------------------
 # TIMEOUT
 # ---------------------------------
 print(
  cmd + " TIMEOUT:",
  rec_buff.decode()
 )
 print(
  "[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
   cmd,
   utime.ticks_diff(
    utime.ticks_ms(),
    t_start
   ),
   utime.ticks_diff(
    utime.ticks_ms(),
    t_start
   ) / 1000
  )
 )
 return rec_buff


def send_at_get_response2(cmd, back, timeout=TIMEOUT):
 rec_buff = b''
 gsm_module.write((cmd + '\r\n').encode())
 prvmills = utime.ticks_ms()
 while (utime.ticks_ms() - prvmills) < timeout:
  wdt.feed()
  if (WD == True):
   wdt.feed()
  if gsm_module.any():
   rec_buff = b"".join([rec_buff, read_uart(1)])
 if len(rec_buff) > 0:
  response = rec_buff.decode()
  if back not in response:
   print(cmd + ' back:\t' + rec_buff.decode())
  else:
   print(rec_buff.decode())
 else:
  print(cmd + ' no responce')
  print("Response information is: ", rec_buff)
 return rec_buff


def tcp_send(data):
 t_total = time.ticks_ms()
 length = len(data)
 print("TCP SEND length:", length)
 # =================================
 # CIPSEND
 # =================================
 t = time.ticks_ms()
 gsm_module.write(
  ("AT+CIPSEND=" + str(length) + "\r\n").encode()
 )
 print(
  "[TIME] CIPSEND command:",
  time.ticks_diff(time.ticks_ms(), t),
  "ms"
 )
 # =================================
 # WAIT FOR >
 # =================================
 t = time.ticks_ms()
 response = b""
 while time.ticks_diff(time.ticks_ms(), t) < 5000:
  if (WD == True):
   wdt.feed()
  led.toggle()
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    if b">" in response:
     break
  time.sleep_ms(1)
 print("CIPSEND RX:", response)
 if b">" not in response:
  print("CIPSEND prompt timeout")
  print(
   "[TIME] TCP SEND TOTAL:",
   time.ticks_diff(time.ticks_ms(), t_total),
   "ms"
  )
  return False
 print(
  "[TIME] WAIT FOR >:",
  time.ticks_diff(time.ticks_ms(), t),
  "ms"
 )
 # =================================
 # SEND MQTT PACKET
 # =================================
 t = time.ticks_ms()
 total_written = 0
 while total_written < length:
  written = gsm_module.write(
   data[total_written:]
  )
  if written is None or written <= 0:
   time.sleep_ms(1)
   continue
  total_written += written
 print(
  "[TIME] UART WRITE:",
  time.ticks_diff(time.ticks_ms(), t),
  "ms"
 )
 print(
  "UART total written:",
  total_written
 )
 # =================================
 # WAIT FOR SEND OK
 # =================================
 t = time.ticks_ms()
 response = b""
 while time.ticks_diff(time.ticks_ms(), t) < 10000:
  if (WD == True):
   wdt.feed()
  led.toggle()
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    print("SEND RX:", chunk)
    if b"SEND OK" in response:
     # Preserve any TCP payload that arrived in the same UART read
     # as SEND OK. MQTT CONNACK can arrive immediately after the
     # CONNECT packet and must not be discarded here.
     global TCP_RX_BUFFER
     send_ok_pos = response.find(b"SEND OK") + len(b"SEND OK")
     trailing = response[send_ok_pos:]
     if trailing:
      TCP_RX_BUFFER += trailing

     print(
      "[TIME] WAIT SEND RESULT:",
      time.ticks_diff(time.ticks_ms(), t),
      "ms"
     )
     print(
      "[TIME] TCP SEND TOTAL:",
      time.ticks_diff(
       time.ticks_ms(),
       t_total
      ),
      "ms"
     )
     return True
    if b"SEND FAIL" in response:
     print(
      "SEND FAIL:",
      response
     )
     return False
    if b"ERROR" in response:
     print(
      "SEND ERROR:",
      response
     )
     return False
  time.sleep_ms(1)
 print(
  "SEND TIMEOUT:",
  response
 )
 print(
  "[TIME] TCP SEND TOTAL:",
  time.ticks_diff(
   time.ticks_ms(),
   t_total
  ),
  "ms"
 )
 return False


def tcp_receive(timeout=5000):
 global TCP_RX_BUFFER

 t_start = time.ticks_ms()
 response = TCP_RX_BUFFER
 TCP_RX_BUFFER = b''

 last_data = t_start

 while time.ticks_diff(time.ticks_ms(), t_start) < timeout:
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    last_data = time.ticks_ms()

    # MQTT CONNACK is four bytes. It can be raw or wrapped in
    # SIM800/SIM868 +IPD framing; searching the accumulated bytes
    # works in both cases.
    if b'\x20\x02' in response:
     break

  # Once some data arrived, allow a short quiet period so that a
  # fragmented UART response can complete without waiting the full
  # timeout.
  if response and time.ticks_diff(time.ticks_ms(), last_data) >= 200:
   break

  time.sleep_ms(1)

 return response


# SIM868 CONFIGURATION
# GP17 is shared with SD CS, but SD logging is disabled in config.py
# for this test. DTR LOW wakes the SIM868 from sleep.
sim_dtr = Pin(17, Pin.OUT, value=0)
# GP14 is PWR: pulling it LOW shuts the module down.
# Keep it HIGH to avoid an unintended shutdown during Pico boot.
sim_pwr = Pin(14, Pin.OUT, value=1)
uart_gsm_port = 0
uart_gsm_baute = 115200
gsm_module = machine.UART(uart_gsm_port, uart_gsm_baute)
TCP_RX_BUFFER = b''

# SIM868 GNSS NMEA stream shares UART0 with AT and TCP data.
NMEA_SCAN_BUFFER = b''
NMEA_RX_BUFFER = b''
NMEA_BUFFER_LIMIT = 4096

def _capture_nmea(data):
 global NMEA_SCAN_BUFFER, NMEA_RX_BUFFER
 if not data:
  return
 NMEA_SCAN_BUFFER += data
 while True:
  start = NMEA_SCAN_BUFFER.find(b'

print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(b'\\n')
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + b'\\n'
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]


def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data


def poll_uart():
 # Called by GPS.read() while the application is otherwise idle.
 # The tracker currently has no MQTT downlink consumer; bytes read here
 # are retained in the NMEA buffer when they are GNSS sentences.
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0


def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data
 last_data = t_start

 while time.ticks_diff(time.ticks_ms(), t_start) < timeout:
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    last_data = time.ticks_ms()

    # MQTT CONNACK is four bytes. It can be raw or wrapped in
    # SIM800/SIM868 +IPD framing; searching the accumulated bytes
    # works in both cases.
    if b'\x20\x02' in response:
     break

  # Once some data arrived, allow a short quiet period so that a
  # fragmented UART response can complete without waiting the full
  # timeout.
  if response and time.ticks_diff(time.ticks_ms(), last_data) >= 200:
   break

  time.sleep_ms(1)

 return response


# SIM868 CONFIGURATION
# GP17 is shared with SD CS, but SD logging is disabled in config.py
# for this test. DTR LOW wakes the SIM868 from sleep.
sim_dtr = Pin(17, Pin.OUT, value=0)
# GP14 is PWR: pulling it LOW shuts the module down.
# Keep it HIGH to avoid an unintended shutdown during Pico boot.
sim_pwr = Pin(14, Pin.OUT, value=1)
uart_gsm_port = 0
uart_gsm_baute = 115200
gsm_module = machine.UART(uart_gsm_port, uart_gsm_baute)
TCP_RX_BUFFER = b''
print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(b'\n')
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + b'\n'
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]


def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data


def poll_uart():
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0


def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data
print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(b'\\n')
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + b'\\n'
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]


def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data


def poll_uart():
 # Called by GPS.read() while the application is otherwise idle.
 # The tracker currently has no MQTT downlink consumer; bytes read here
 # are retained in the NMEA buffer when they are GNSS sentences.
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0


def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data
 last_data = t_start

 while time.ticks_diff(time.ticks_ms(), t_start) < timeout:
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    last_data = time.ticks_ms()

    # MQTT CONNACK is four bytes. It can be raw or wrapped in
    # SIM800/SIM868 +IPD framing; searching the accumulated bytes
    # works in both cases.
    if b'\x20\x02' in response:
     break

  # Once some data arrived, allow a short quiet period so that a
  # fragmented UART response can complete without waiting the full
  # timeout.
  if response and time.ticks_diff(time.ticks_ms(), last_data) >= 200:
   break

  time.sleep_ms(1)

 return response


# SIM868 CONFIGURATION
# GP17 is shared with SD CS, but SD logging is disabled in config.py
# for this test. DTR LOW wakes the SIM868 from sleep.
sim_dtr = Pin(17, Pin.OUT, value=0)
# GP14 is PWR: pulling it LOW shuts the module down.
# Keep it HIGH to avoid an unintended shutdown during Pico boot.
sim_pwr = Pin(14, Pin.OUT, value=1)
uart_gsm_port = 0
uart_gsm_baute = 115200
gsm_module = machine.UART(uart_gsm_port, uart_gsm_baute)
TCP_RX_BUFFER = b''
print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(bytes([10]))
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + bytes([10])
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]

def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data

def poll_uart():
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0

def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data

print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(b'\\n')
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + b'\\n'
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]


def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data


def poll_uart():
 # Called by GPS.read() while the application is otherwise idle.
 # The tracker currently has no MQTT downlink consumer; bytes read here
 # are retained in the NMEA buffer when they are GNSS sentences.
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0


def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data
 last_data = t_start

 while time.ticks_diff(time.ticks_ms(), t_start) < timeout:
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    last_data = time.ticks_ms()

    # MQTT CONNACK is four bytes. It can be raw or wrapped in
    # SIM800/SIM868 +IPD framing; searching the accumulated bytes
    # works in both cases.
    if b'\x20\x02' in response:
     break

  # Once some data arrived, allow a short quiet period so that a
  # fragmented UART response can complete without waiting the full
  # timeout.
  if response and time.ticks_diff(time.ticks_ms(), last_data) >= 200:
   break

  time.sleep_ms(1)

 return response


# SIM868 CONFIGURATION
# GP17 is shared with SD CS, but SD logging is disabled in config.py
# for this test. DTR LOW wakes the SIM868 from sleep.
sim_dtr = Pin(17, Pin.OUT, value=0)
# GP14 is PWR: pulling it LOW shuts the module down.
# Keep it HIGH to avoid an unintended shutdown during Pico boot.
sim_pwr = Pin(14, Pin.OUT, value=1)
uart_gsm_port = 0
uart_gsm_baute = 115200
gsm_module = machine.UART(uart_gsm_port, uart_gsm_baute)
TCP_RX_BUFFER = b''
print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(b'\n')
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + b'\n'
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]


def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data


def poll_uart():
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0


def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data
print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################)
  if start < 0:
   if len(NMEA_SCAN_BUFFER) > 128:
    NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[-128:]
   break
  if start > 0:
   NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[start:]
  end = NMEA_SCAN_BUFFER.find(b'\\n')
  if end < 0:
   break
  line = NMEA_SCAN_BUFFER[:end].strip()
  NMEA_SCAN_BUFFER = NMEA_SCAN_BUFFER[end + 1:]
  if (line.startswith((b'$GP', b'$GN', b'$GL', b'$GA',
                       b'$GB', b'$BD', b'$GQ'))
      and b',' in line and b'*' in line and len(line) < 160):
   NMEA_RX_BUFFER += line + b'\\n'
 if len(NMEA_RX_BUFFER) > NMEA_BUFFER_LIMIT:
  NMEA_RX_BUFFER = NMEA_RX_BUFFER[-NMEA_BUFFER_LIMIT:]


def read_uart(size=None):
 if size is None:
  data = gsm_module.read()
 else:
  data = gsm_module.read(size)
 if data:
  _capture_nmea(data)
 return data


def poll_uart():
 # Called by GPS.read() while the application is otherwise idle.
 # The tracker currently has no MQTT downlink consumer; bytes read here
 # are retained in the NMEA buffer when they are GNSS sentences.
 if gsm_module.any():
  data = read_uart()
  return len(data) if data else 0
 return 0


def take_nmea_data():
 global NMEA_RX_BUFFER
 data = NMEA_RX_BUFFER
 NMEA_RX_BUFFER = b''
 return data
 last_data = t_start

 while time.ticks_diff(time.ticks_ms(), t_start) < timeout:
  if gsm_module.any():
   chunk = read_uart()
   if chunk:
    response += chunk
    last_data = time.ticks_ms()

    # MQTT CONNACK is four bytes. It can be raw or wrapped in
    # SIM800/SIM868 +IPD framing; searching the accumulated bytes
    # works in both cases.
    if b'\x20\x02' in response:
     break

  # Once some data arrived, allow a short quiet period so that a
  # fragmented UART response can complete without waiting the full
  # timeout.
  if response and time.ticks_diff(time.ticks_ms(), last_data) >= 200:
   break

  time.sleep_ms(1)

 return response


# SIM868 CONFIGURATION
# GP17 is shared with SD CS, but SD logging is disabled in config.py
# for this test. DTR LOW wakes the SIM868 from sleep.
sim_dtr = Pin(17, Pin.OUT, value=0)
# GP14 is PWR: pulling it LOW shuts the module down.
# Keep it HIGH to avoid an unintended shutdown during Pico boot.
sim_pwr = Pin(14, Pin.OUT, value=1)
uart_gsm_port = 0
uart_gsm_baute = 115200
gsm_module = machine.UART(uart_gsm_port, uart_gsm_baute)
TCP_RX_BUFFER = b''
print(gsm_module)


# WAKE THE MODULE
def power_on_off():
 print("Waking SIM868 via DTR (GP17 LOW)")
 # Keep PWR high: GP14 LOW would shut the module down.
 sim_pwr.value(1)
 sim_dtr.value(0)
 time.sleep(5)
 print("DTR wake-up wait completed")
 
 # ============================================================
# TIME MEASUREMENT HELPERS
# ============================================================

def ms():
 return time.ticks_ms()


def elapsed(start):
 return time.ticks_diff(time.ticks_ms(), start)


def print_step(name, start):
 print("[TIME] {:<25} {:>6} ms ({:.3f} s)".format(
  name,
  elapsed(start),
  elapsed(start) / 1000
 ))


# ============================================================
# MODEM INITIALIZATION
# ============================================================

def modem_init():

 init_start = ms()

 print("")
 print("========================================")
 print("MODEM INITIALIZATION")
 print("========================================")

 # -------------------------
 # MODEM
 # -------------------------

 if not send_at("AT", "OK"):
  print("Modem not responding")
  return False

 # -------------------------
 # SIM CARD
 # -------------------------

 if not send_at("AT+CPIN?", "OK"):
  print("SIM card not ready")
  return False

 # -------------------------
 # GSM NETWORK
 # -------------------------

 if not wait_for_network():
  print("No GSM network")
  return False

 # -------------------------
 # SIGNAL
 # -------------------------

 if not send_at("AT+CSQ", "OK"):
  print("CSQ failed")
  return False

 # -------------------------
 # GPRS ATTACH
 # -------------------------

 if not send_at("AT+CGATT?", "OK"):
  print("GPRS attach check failed")
  return False

 # -------------------------
 # GPRS DATA SESSION
 # -------------------------

 if not send_at(
  "AT+CIPSHUT",
  "SHUT OK",
  10000
 ):
  print("CIPSHUT failed")
  return False

 # krátka pauza môže zostať
 time.sleep_ms(200)

 if not send_at(
  'AT+CSTT="internet"',
  "OK"
 ):
  print("CSTT failed")
  return False

 time.sleep_ms(200)

 if not send_at(
  "AT+CIICR",
  "OK",
  10000
 ):
  print("CIICR failed")
  return False

 # Po CIICR nechaj modem chvíľu stabilizovať
 time.sleep_ms(500)

 if not send_at(
  "AT+CIFSR",
  "."
 ):
  print("CIFSR failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # TCP SOCKET
 # -------------------------
 cmd = 'AT+CIPSTART="TCP","{}","{}"'.format(
    MQTT_HOST,
    MQTT_PORT
 )

 if not send_at(
    cmd,
    "CONNECT OK",
    20000
 ):
  print("TCP connection failed")
  return False

 time.sleep_ms(200)

 # -------------------------
 # STATUS
 # -------------------------

 send_at(
  "AT+CIPSTATUS",
  "STATE:",
  3000
 )
 # -------------------------
 # TOTAL
 # -------------------------
 total = elapsed(init_start)
 print("")
 print("========================================")
 print("MODEM INITIALIZATION COMPLETE")
 print(
  "TOTAL TIME: {} ms ({:.3f} s)".format(
   total,
   total / 1000
  )
 )
 print("========================================")
 print("Modem initialization successful")
 return True


# ============================================================
# NETWORK CHECK
# ============================================================

def check_network():

 t = ms()

 resp = send_at_get_response(
  "AT+CREG?",
  "OK"
 ).decode()

 print_step("check_network CREG", t)

 if "+CREG: 0,1" in resp:
  return True

 if "+CREG: 0,5" in resp:
  return True

 return False


# ============================================================
# WAITING FOR GSM NETWORK
# ============================================================

def wait_for_network(timeout=180):

 total_start = ms()

 print("Waiting for GSM network...")

 while elapsed(total_start) < timeout * 1000:

  t = ms()

  reg = send_at_get_response(
   "AT+CREG?",
   "OK"
  ).decode()

  print(reg)
  print_step("CREG query", t)

  if "+CREG: 0,1" in reg or "+CREG: 0,5" in reg:

   print("GSM registered")

   print(
    "[TIME] GSM registration total: {} ms ({:.3f} s)".format(
     elapsed(total_start),
     elapsed(total_start) / 1000
    )
   )

   return True

  t = ms()
  time.sleep_ms(500)
  print_step("network sleep .5s", t)

 print("Network timeout")

 print(
  "[TIME] GSM registration timeout: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return False


# ============================================================
# GET NETWORK INFO
# ============================================================

def get_bts_info():
 result = {
  "mcc": "",
  "mnc": "",
  "bsic": 0,
  "cellid": 0,
  "lac": 0
 }

 try:
  if not send_at(
   "AT+CENG=4,0",
   "OK",
   3000
  ):
   print("CENG enable failed")
   return result

  response = send_at_get_response(
   "AT+CENG?",
   "OK",
   3000
  )

  try:
   text = response.decode()
  except Exception:
   text = str(response)

  print("CENG response:")
  print(text)

  for line in text.splitlines():
   line = line.strip()

   # Serving cell is +CENG: 0.
   # +CENG: 1.. are neighbouring cells.
   if not line.startswith("+CENG: 0"):
    continue

   parts = line.split(",")

   # SIM868 AT+CENG=4,0 serving-cell format observed:
   # +CENG: 0,"bcch,rxl,rxq,mcc,mnc,bsic,cellid,rla,txp,lac,..."
   if len(parts) < 11:
    print("Invalid CENG response:", line)
    continue

   try:
    result["mcc"] = parts[4].strip().strip('"')
    result["mnc"] = parts[5].strip().strip('"')
    result["bsic"] = int(parts[6].strip().strip('"'))
    result["cellid"] = int(parts[7].strip().strip('"'), 16)
    result["lac"] = int(parts[10].strip().strip('"'), 16)
   except Exception as e:
    print("CENG parse error:", e)

   break

 except Exception as e:
  print("BTS info error:", e)

 print("BTS info:", result)
 return result


def get_network_info():

 total_start = ms()

 csq = 0
 creg = 0
 cgatt = 0

 # -------------------------
 # SIGNAL QUALITY
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CSQ",
  "OK"
 )
 print_step("AT+CSQ", t)

 try:
  text = response.decode()
  if "+CSQ:" in text:
   value = text.split("+CSQ:")[1].split(",")[0].strip()
   csq = int(value)
   if csq == 99:
    csq = 0
 except Exception:
  csq = 0

 # -------------------------
 # NETWORK REGISTRATION
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CREG?",
  "OK"
 )
 print_step("AT+CREG?", t)

 try:
  text = response.decode()
  if "+CREG:" in text:
   value = text.split("+CREG:")[1].split(",")[1].split()[0]
   creg = int(value)
 except Exception:
  creg = 0

 # -------------------------
 # GPRS ATTACH
 # -------------------------
 t = ms()
 response = send_at_get_response(
  "AT+CGATT?",
  "OK"
 )
 print_step("AT+CGATT?", t)

 try:
  text = response.decode()
  if "+CGATT:" in text:
   value = text.split("+CGATT:")[1].split()[0]
   cgatt = int(value)
 except Exception:
  cgatt = 0

 # -------------------------
 # SERVING BTS
 # -------------------------
 bts = get_bts_info()

 print(
  "[TIME] get_network_info total: {} ms ({:.3f} s)".format(
   elapsed(total_start),
   elapsed(total_start) / 1000
  )
 )

 return {
  "csq": csq,
  "creg": creg,
  "cgatt": cgatt,
  "mcc": bts["mcc"],
  "mnc": bts["mnc"],
  "bsic": bts["bsic"],
  "cellid": bts["cellid"],
  "lac": bts["lac"]
 }

# ============================================================
# TCP CONNECTION CHECK
# ============================================================

def tcp_check():

    print("Checking TCP connection")

    response = send_at_get_response(
        "AT+CIPSTATUS",
        "STATE:",
        3000
    )

    try:
        text = response.decode()
    except Exception:
        print("TCP status decode failed")
        return False

    if "STATE: CONNECT OK" in text:
        print("TCP connection OK")
        return True

    print("TCP connection NOT active")
    print(text)

    return False


# ============================================================
# TCP RECONNECT
# ============================================================

def tcp_reconnect():

    print("")
    print("========================================")
    print("TCP RECONNECT")
    print("========================================")

    # --------------------------------------------------------
    # CHECK IF TCP IS STILL ALIVE
    # --------------------------------------------------------

    if tcp_check():
        print("TCP already connected")
        return True

    # --------------------------------------------------------
    # CHECK GSM NETWORK
    # --------------------------------------------------------

    if not check_network():
        print("TCP reconnect failed: no GSM network")
        return False

    # --------------------------------------------------------
    # RESET IP SESSION
    # --------------------------------------------------------

    print("Resetting IP session")

    if not send_at(
        "AT+CIPSHUT",
        "SHUT OK",
        10000
    ):
        print("TCP reconnect: CIPSHUT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # APN
    # --------------------------------------------------------

    if not send_at(
        'AT+CSTT="internet"',
        "OK"
    ):
        print("TCP reconnect: CSTT failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # START GPRS DATA SESSION
    # --------------------------------------------------------

    if not send_at(
        "AT+CIICR",
        "OK",
        10000
    ):
        print("TCP reconnect: CIICR failed")
        return False

    time.sleep_ms(500)

    # --------------------------------------------------------
    # GET IP ADDRESS
    # --------------------------------------------------------

    if not send_at(
        "AT+CIFSR",
        ".",
        5000
    ):
        print("TCP reconnect: CIFSR failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # OPEN TCP SOCKET
    # --------------------------------------------------------

    command = (
        'AT+CIPSTART="TCP","' +
        str(MQTT_HOST) +
        '","' +
        str(MQTT_PORT) +
        '"'
    )

    print(
        "Opening TCP:",
        MQTT_HOST,
        MQTT_PORT
    )

    if not send_at(
        command,
        "CONNECT OK",
        20000
    ):
        print("TCP reconnect: CIPSTART failed")
        return False

    time.sleep_ms(200)

    # --------------------------------------------------------
    # VERIFY CONNECTION
    # --------------------------------------------------------

    if not tcp_check():
        print("TCP reconnect verification failed")
        return False

    print("")
    print("========================================")
    print("TCP CONNECTION RESTORED")
    print("========================================")

    return True


# MODEM RESET
def modem_reset():

 print("Resetting modem with AT+CFUN=1,1")

 gsm_module.write(
  b"AT+CFUN=1,1\r\n"
 )

 # SIM868 sa teraz môže reštartovať.
 # Odpoveď nemusí byť spoľahlivo dostupná.

 time.sleep(10)

 print("Modem reset wait completed")

 return True
#####################  DEFINITION OF FUNCTIONS  #####################
#####################################################################