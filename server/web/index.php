<?php
if (empty($_GET["time"])) {
?>
<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN" "http://www.w3.org/TR/html4/loose.dtd">
<html>
<head>
 <title> GPS logging and tracking </title>
 <link rel="SHORTCUT ICON" href="favicon.ico" type="image/x-icon">
 <meta http-equiv="Expires" CONTENT="Sun, 12 May 2003 00:36:05 GMT">
 <meta http-equiv="Pragma" CONTENT="no-cache">
 <meta http-equiv="Content-Type" content="text/html; charset=windows-1250">
 <meta http-equiv="Cache-control" content="no-cache">
 <meta http-equiv="Content-Language" content="sk">
 <meta name="google-site-verification" content="GHY_X_yeijpdBowWr_AKSMWAT8WQ-ILU-Z441AsYG9A">
 <meta name="GOOGLEBOT" CONTENT="noodp">
 <meta name="pagerank" content="10">
 <meta name="msnbot" content="robots-terms">
 <meta name="msvalidate.01" content="B786069E75B8F08919826E2B980B971A">
 <meta name="revisit-after" content="2 days">
 <meta name="robots" CONTENT="index, follow">
 <meta name="alexa" content="100">
 <meta name="distribution" content="Global">
 <meta name="keywords" lang="sk" content="gps, logging, tracking">
 <meta name="description" content="Webpage for GPS logging">
 <meta name="Author" content="ZTK-Comp WEBHOSTING">
 <meta name="copyright" content="(c) 2015 ZTK-Comp">
 <link href="calendar.css" type="text/css" rel="stylesheet">
</head>
<body bgcolor="silver">

<?php
date_default_timezone_set('Europe/Bratislava');
} else {
?>
<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN" "http://www.w3.org/TR/html4/loose.dtd">
<html>
<head>
 <title> GPS </title>
</head>
<body>
<?php
}

// Read-only profiling: enabled on the test page with ?perf=1 (& other parameters).
$gps_perf_enabled = isset($_GET['perf']) && $_GET['perf'] === '1';
$gps_perf = array();
$gps_perf_request_start = microtime(true);
$gps_perf_address_queries = 0;
$gps_perf_address_cache_hits = 0;
$gps_perf_address_misses = 0;
$gps_perf_address_log_writes = 0;
$gps_perf_address_seconds = 0.0;
$gps_perf_calendar_rows = 0;

$starttime = explode(' ', microtime());
$starttime = $starttime[1] + $starttime[0];

$ip=$_SERVER["REMOTE_ADDR"]; 
@include"_config.php";


if (empty($_GET["day"])) $day=Date("d");
if (isset($_GET["day"])) $day=$_GET["day"];

if (empty($_GET["month"])) $month=Date("m");
if (isset($_GET["month"])) $month=$_GET["month"]; 

if (empty($_GET["year"])) $year=Date("Y");
if (isset($_GET["year"])) $year=$_GET["year"];

if (empty($_GET["hour"])) $hour=Date("H");
if (isset($_GET["hour"])) $hour=$_GET["hour"];

if (empty($_GET["minute"])) $minute=Date("i");
if (isset($_GET["minute"])) $minute=$_GET["minute"];

if (empty($_GET["second"])) $second=Date("s");
if (isset($_GET["second"])) $second=$_GET["second"];

if (isset($_GET["lat"])) $lat=$_GET["lat"];
if (isset($_GET["lon"])) $lon=$_GET["lon"];
if (isset($_GET["alt"])) $alt=round($_GET["alt"]);

if (empty($_GET["acc"])) $acc="10.0";
if (isset($_GET["acc"])) $acc=$_GET["acc"];

if (empty($_GET["spd"])) $spd="0";
if (isset($_GET["spd"])) $spd=$_GET["spd"];

if (empty($_GET["speed"])) $spd="0";
if (isset($_GET["speed"])) $spd=$_GET["speed"];


if (isset($_GET["sat"])) $sat=$_GET["sat"];

if (empty($_GET["bat"])) $bat="";
if (isset($_GET["bat"])) $bat=$_GET["bat"];


if (empty($_GET["devicerpi"])) $devicerpi="";
if (isset($_GET["devicerpi"])) $devicerpi=$_GET["devicerpi"];

if (empty($_POST["devicerpi"])) $_POST["devicerpi"]=$devicerpi;
if (isset($_POST["devicerpi"])) $devicerpi=$_POST["devicerpi"];

// Normalize date parameters and escape the selected device for SQL queries.
$year = (int)$year;
$month = (int)$month;
$day = (int)$day;
if (!checkdate($month, $day, $year)) {
    $year = (int)date('Y');
    $month = (int)date('m');
    $day = (int)date('d');
}
$devicerpi_sql = mysqli_real_escape_string($spojenie, $devicerpi);
$dayStart = sprintf('%04d-%02d-%02d 00:00:00', $year, $month, $day);
// GPS time is stored as UTC VARCHAR: compare to UTC strings to use index.
$day_local_start = new DateTimeImmutable($dayStart, new DateTimeZone('Europe/Bratislava'));
$utc_timezone = new DateTimeZone('UTC');
// Compute the next LOCAL midnight before converting to UTC (DST-safe).
$day_utc_start_sql = mysqli_real_escape_string($spojenie, $day_local_start->setTimezone($utc_timezone)->format('Y-m-d H:i:s'));
$day_utc_end_sql = mysqli_real_escape_string($spojenie, $day_local_start->modify('+1 day')->setTimezone($utc_timezone)->format('Y-m-d H:i:s'));
$day_local_start_sql = mysqli_real_escape_string($spojenie, $dayStart);
$day_local_end_sql = mysqli_real_escape_string($spojenie, $day_local_start->modify('+1 day')->format('Y-m-d H:i:s'));

function gps_display_time($gpsTime, array $row) {
    $localTimezone = new DateTimeZone('Europe/Bratislava');
    if (!empty($gpsTime)) {
        try {
            return (new DateTimeImmutable($gpsTime, new DateTimeZone('UTC')))
                ->setTimezone($localTimezone)->format('Y-m-d H:i:s');
        } catch (Exception $e) {}
    }
    $value = sprintf('%04d-%02d-%02d %02d:%02d:%02d',
        (int)($row['year'] ?? 0), (int)($row['month'] ?? 0),
        (int)($row['day'] ?? 0), (int)($row['hour'] ?? 0),
        (int)($row['minute'] ?? 0), (int)($row['second'] ?? 0));
    $date = DateTimeImmutable::createFromFormat('!Y-m-d H:i:s', $value, $localTimezone);
    return $date ? $date->format('Y-m-d H:i:s') : '---';
}


if (empty($_GET["direction"])) $direction="0.0";
if (isset($_GET["direction"])) $direction=$_GET["direction"];

if (empty($_GET["dir"])) $direction="0.0";
if (isset($_GET["dir"])) $direction=$_GET["dir"];

if (empty($_GET["temprpi"])) $temprpi="";
if (isset($_GET["temprpi"])) $temprpi=$_GET["temprpi"];

if (empty($_GET["loadrpi"])) $loadrpi="";
if (isset($_GET["loadrpi"])) $loadrpi=$_GET["loadrpi"];



### BTS RELATED
if (empty($_GET["MCC"])) $mcc="";
if (isset($_GET["MCC"])) $mcc=$_GET["MCC"];

if (empty($_GET["MNC"])) $mnc="";
if (isset($_GET["MNC"])) $mnc=$_GET["MNC"];

if (empty($_GET["BSIC"])) $bsic="";
if (isset($_GET["BSIC"])) $bsic=$_GET["BSIC"];

if (empty($_GET["CELLID"])) $cellid="";
if (isset($_GET["CELLID"])) $cellid=$_GET["CELLID"];

if (empty($_GET["LAC"])) $lac="";
if (isset($_GET["LAC"])) $lac=$_GET["LAC"];



// Only the current calendar month is read from the live table.
// Previous months are stored in the archive.
$requestedMonth = sprintf('%04d-%02d', (int)$year, (int)$month);
$currentMonth = date('Y-m');
if ($requestedMonth === $currentMonth) {
 $MySQL_table=$MySQL_table1;
}
else {
 $MySQL_table=$MySQL_table2;
}


$count_sql = "SELECT COUNT(*) AS total FROM $MySQL_table WHERE devicerpi='$devicerpi_sql' AND ((NULLIF(time, '') IS NOT NULL AND time >= '$day_utc_start_sql' AND time < '$day_utc_end_sql') OR ((time IS NULL OR time = '') AND year = $year AND month = '".sprintf('%02d', $month)."' AND day = '".sprintf('%02d', $day)."'))";
$gps_perf_t0 = microtime(true);
$count_result = mysqli_query($spojenie,$count_sql);
$gps_perf['count_query'] = microtime(true) - $gps_perf_t0;
$count_row = mysqli_fetch_assoc($count_result);
$tracking_list_db_row_total = $count_row['total'];

$step = 1;

if ($tracking_list_db_row_total > 2000) {
 $step = 2;   // približne 1 bod/min
}
if ($tracking_list_db_row_total > 4000) {
 $step = 3;   // približne 1 bod/min
}
if ($tracking_list_db_row_total > 6000) {
 $step = 4;   // približne 1 bod/min
}
if ($tracking_list_db_row_total > 8000) {
 $step = 5;   // približne 1 bod/min
}
if ($tracking_list_db_row_total > 10000) {
 $step = 6;   // približne 1 bod/min
}
if ($tracking_list_db_row_total > 15000) {
 $step = 7;   // približne 1 bod/min
}
if ($tracking_list_db_row_total > 20000) {
 $step = 10;   // každý 10. bod
}
if ($tracking_list_db_row_total > 25000) {
 $step = 30;
}


$sql = "SELECT g.*, COALESCE(b.address, '- - -') AS bts_address
        FROM $MySQL_table g
        LEFT JOIN $MySQL_table7 b
          ON b.technology = 'GSM'
         AND b.location_type = 'tower'
         AND b.mcc = g.mcc
         AND b.mnc = g.mnc
         AND b.cellid = g.cellid
        WHERE g.devicerpi='$devicerpi_sql'
          AND ((NULLIF(g.time, '') IS NOT NULL AND g.time >= '$day_utc_start_sql' AND g.time < '$day_utc_end_sql')
               OR ((g.time IS NULL OR g.time = '') AND g.year = $year AND g.month = '".sprintf('%02d', $month)."' AND g.day = '".sprintf('%02d', $day)."'))
          AND (
               g.id MOD $step = 0
               OR g.id = (
                   SELECT g2.id
                   FROM $MySQL_table g2
                   WHERE g2.devicerpi='$devicerpi_sql'
                     AND ((NULLIF(g2.time, '') IS NOT NULL AND g2.time >= '$day_utc_start_sql' AND g2.time < '$day_utc_end_sql')
                          OR ((g2.time IS NULL OR g2.time = '') AND g2.year = $year AND g2.month = '".sprintf('%02d', $month)."' AND g2.day = '".sprintf('%02d', $day)."'))
                   ORDER BY COALESCE(CONVERT_TZ(STR_TO_DATE(SUBSTRING(REPLACE(REPLACE(NULLIF(g2.time, ''), 'T', ' '), 'Z', ''), 1, 19), '%Y-%m-%d %H:%i:%s'), 'UTC', 'Europe/Bratislava'), STR_TO_DATE(CONCAT(g2.year, '-', LPAD(g2.month, 2, '0'), '-', LPAD(g2.day, 2, '0'), ' ', LPAD(g2.hour, 2, '0'), ':', LPAD(g2.minute, 2, '0'), ':', LPAD(g2.second, 2, '0')), '%Y-%m-%d %H:%i:%s')) DESC, g2.id DESC
                   LIMIT 1
               )
          )
        ORDER BY COALESCE(CONVERT_TZ(STR_TO_DATE(SUBSTRING(REPLACE(REPLACE(NULLIF(g.time, ''), 'T', ' '), 'Z', ''), 1, 19), '%Y-%m-%d %H:%i:%s'), 'UTC', 'Europe/Bratislava'), STR_TO_DATE(CONCAT(g.year, '-', LPAD(g.month, 2, '0'), '-', LPAD(g.day, 2, '0'), ' ', LPAD(g.hour, 2, '0'), ':', LPAD(g.minute, 2, '0'), ':', LPAD(g.second, 2, '0')), '%Y-%m-%d %H:%i:%s')) DESC, g.id DESC";
$gps_perf_t0 = microtime(true);
$tracking_list_db = mysqli_query($spojenie,$sql);
$gps_perf['gps_query'] = microtime(true) - $gps_perf_t0;


$tracking_list_db_row = mysqli_num_rows ($tracking_list_db);

// Device metadata lives in a small lookup table, independent of GPS records.
// Include every registered vehicle even if it has no points for this date.
$gps_devices = array();
$gps_perf_t0 = microtime(true);
$devices_result = mysqli_query($spojenie,
    "SELECT devicerpi, name FROM gps_devices ORDER BY name, devicerpi");
if (!$devices_result) {
    die('Unable to load GPS devices. Check gps_devices table.');
}
$gps_perf['devices_query'] = microtime(true) - $gps_perf_t0;
while ($device_row = mysqli_fetch_assoc($devices_result)) {
    $gps_devices[$device_row['devicerpi']] = $device_row['name'];
}

$selected_name = $gps_devices[$devicerpi] ?? $devicerpi;
$selected_devicerpi = ($devicerpi === '') ? 'Vyber vozidlo' : $selected_name;

echo '<div class="gps-toolbar">
    <form class="gps-vehicle-form" method="post" action="index.php?year='.(int)$year.'&amp;month='.(int)$month.'&amp;day='.(int)$day.'">
        <label for="gps-vehicle-select" class="gps-vehicle-label">Vozidlo</label>
        <select id="gps-vehicle-select" name="devicerpi" required>
            <option value="" disabled'.($devicerpi === '' ? ' selected' : '').'>Vyber vozidlo</option>';

foreach ($gps_devices as $device_id => $vehicle_name) {
    $option_id = htmlspecialchars($device_id, ENT_QUOTES, 'UTF-8');
    $option_label = htmlspecialchars($vehicle_name, ENT_QUOTES, 'UTF-8');
    $selected = ($device_id === $devicerpi) ? ' selected' : '';
    echo '<option value="'.$option_id.'"'.$selected.'>'.$option_label.' - '.$option_id.'</option>';
}

echo '  </select>
        <button type="submit">Potvrdiť</button>
    </form>
</div>';

// Build one month-wide calendar summary using the existing device/time index.
// Times in GPS tables are UTC strings; calendar days are Europe/Bratislava local days.
$calendar_devices_by_day = array();
$local_tz = new DateTimeZone('Europe/Bratislava');
$utc_tz = new DateTimeZone('UTC');
$local_month_start = new DateTimeImmutable(sprintf('%04d-%02d-01 00:00:00', $year, $month), $local_tz);
$local_month_end = $local_month_start->modify('+1 month');
$utc_month_start = $local_month_start->setTimezone($utc_tz)->format('Y-m-d H:i:s');
$utc_month_end = $local_month_end->setTimezone($utc_tz)->format('Y-m-d H:i:s');
if (!empty($gps_devices)) {
    $quoted_devices = array();
    foreach (array_keys($gps_devices) as $device_id) {
        $quoted_devices[] = "'" . mysqli_real_escape_string($spojenie, $device_id) . "'";
    }
    $calendar_sql = "SELECT devicerpi, local_day FROM (
        SELECT devicerpi, DATE(CONVERT_TZ(time, 'UTC', 'Europe/Bratislava')) AS local_day
        FROM $MySQL_table
        WHERE devicerpi IN (" . implode(',', $quoted_devices) . ")
          AND NULLIF(time, '') IS NOT NULL
          AND time >= '" . mysqli_real_escape_string($spojenie, $utc_month_start) . "'
          AND time < '" . mysqli_real_escape_string($spojenie, $utc_month_end) . "'
        UNION
        SELECT devicerpi, CONCAT(year, '-', LPAD(month, 2, '0'), '-', LPAD(day, 2, '0')) AS local_day
        FROM $MySQL_table
        WHERE devicerpi IN (" . implode(',', $quoted_devices) . ")
          AND (time IS NULL OR time = '')
          AND year = " . (int)$year . "
          AND month = '" . sprintf('%02d', (int)$month) . "'
    ) AS calendar_days
    GROUP BY devicerpi, local_day";
    $gps_perf_t0 = microtime(true);
    $calendar_result = mysqli_query($spojenie, $calendar_sql);
    $gps_perf['calendar_query'] = microtime(true) - $gps_perf_t0;
    if ($calendar_result) {
        while ($calendar_row = mysqli_fetch_assoc($calendar_result)) {
            $gps_perf_calendar_rows++;
            $calendar_day = $calendar_row['local_day'];
            if ($calendar_day !== null) {
                $calendar_devices_by_day[$calendar_day][] = $gps_devices[$calendar_row['devicerpi']];
            }
        }
    }
}

############################################
################# KALENDAR #################
############################################
class Calendar {
    /**
     * Constructor
     */
    public function __construct(){
        $this->naviHref = htmlentities($_SERVER['PHP_SELF']);
    }
    /********************* PROPERTY ********************/
    public $dayLabels = array("Pon","Uto","Str","Štv","Pia","Sob","Ned");
    public $currentYear=0;
    public $currentMonth=0;
    public $currentDay=0;
    public $currentDate=null;
    public $daysInMonth=0;
    public $naviHref= null;
    public $devicesByDay = array();
    public $devicerpi = '';

    /********************* PUBLIC **********************/
    /**
    * print out the calendar
    */
    public function show() {
        $year  = null;
        $month = null;
        $day = null;
        if(null==$year&&isset($_GET['year'])){
            $year = $_GET['year'];
        }else if(null==$year){
            $year = date("Y",time());
        }

        if(null==$month&&isset($_GET['month'])){
            $month = $_GET['month'];
        }else if(null==$month){
            $month = date("m",time());
        }

        if(null==$day&&isset($_GET['day'])){
            $day = $_GET['day'];
        }else if(null==$day){
            $day = date("d",time());
        }

        $this->currentYear=$year;
        $this->currentMonth=$month;
        $this->daysInMonth=$this->_daysInMonth($month,$year);
        $content='<div id="calendar" class="calendar-horizontal">'.
                    '<div class="box">'.$this->_createNavi().'</div>'.
                    '<div class="box-content">'.
                    '<div class="calendar-day-rows" aria-label="Dni vybraného mesiaca">'.
                    '<ul class="dates dates-first" aria-label="Dni 1 až 15">';
        for ($d = 1; $d <= min(15, $this->daysInMonth); $d++) {
            $content .= $this->_showDay($d);
        }
        $content .= '</ul><ul class="dates dates-second" aria-label="Dni 16 až koniec mesiaca">';
        for ($d = 16; $d <= $this->daysInMonth; $d++) {
            $content .= $this->_showDay($d);
        }
        $content .= '</ul></div></div></div>';
        return $content;
    }
    /********************* PRIVATE **********************/
    /**
    * create the li element for ul
    */
    public function _showDay($dayNumber) {
        $date = sprintf('%04d-%02d-%02d',
            (int)$this->currentYear,
            (int)$this->currentMonth,
            (int)$dayNumber
        );
        $weekdayNames = array('Po', 'Ut', 'St', 'Št', 'Pi', 'So', 'Ne');
        $weekdayIndex = (int)date('N', strtotime($date)) - 1;
        $weekday = $weekdayNames[$weekdayIndex];
        $classes = array();
        if ($date === date('Y-m-d')) $classes[] = 'today';
        if ($date === sprintf('%04d-%02d-%02d', (int)$this->currentYear, (int)$this->currentMonth, (int)$this->selectedDAY)) {
            $classes[] = 'selected-day';
        }
        if ($weekdayIndex >= 5) $classes[] = 'weekend';
        $devices = $this->devicesByDay[$date] ?? array();
        $count = count($devices);
        $title = htmlspecialchars(
            $count ? implode(', ', $devices) : 'Bez GPS záznamov',
            ENT_QUOTES, 'UTF-8'
        );
        $activity = $count
            ? '<span class="activity-count">'.$count.' voz.</span>'
            : '<span class="activity-empty" aria-label="Bez GPS záznamov">&ndash;</span>';
        $url = '?year='.(int)$this->currentYear.
            '&amp;month='.sprintf('%02d', (int)$this->currentMonth).
            '&amp;day='.sprintf('%02d', (int)$dayNumber).
            '&amp;devicerpi='.rawurlencode($this->devicerpi);

        return '<li class="'.implode(' ', $classes).'">'.
            '<a title="'.$title.'" href="'.$url.'">'.
            '<span class="weekday">'.$weekday.'</span>'.
            '<span class="day-number">'.sprintf('%02d', $dayNumber).'</span>'.
            $activity.'</a></li>'."\n";
    }
    /** Create calendar navigation */
    public function _createNavi(){
        $devicerpi = $this->devicerpi;
        $nextMonth = $this->currentMonth==12?1:intval($this->currentMonth)+1;
        $nextYear = $this->currentMonth==12?intval($this->currentYear)+1:$this->currentYear;
        $preMonth = $this->currentMonth==1?12:intval($this->currentMonth)-1;
        $preYear = $this->currentMonth==1?intval($this->currentYear)-1:$this->currentYear;
        return
	/* Calendar menu */
            '<div class="header">'.
                '<a class="prev" href="'.$this->naviHref.'?month='.sprintf('%02d',$preMonth).'&amp;year='.$preYear.'&amp;devicerpi='.$this->devicerpi.'"> <<< </a>'.
                '<span class="title"><a href=".">'.date('Y M',strtotime($this->currentYear.'-'.$this->currentMonth.'-1')).' '.date('d').' '.date('H:i').'</a></span>'.
                '<a class="next" href="'.$this->naviHref.'?month='.sprintf("%02d", $nextMonth).'&amp;year='.$nextYear.'&amp;devicerpi='.$this->devicerpi.'"> >>> </a>'.
            '</div>';
    }
    /**
    * create calendar week labels
    */
    public function _createLabels(){
        $content='';
        foreach($this->dayLabels as $index=>$label){
            $content.='<li class="'.($label==6?'end title':'start title').' title">'.$label.'</li>';
        }
        return $content;
    }
    /**
    * calculate number of weeks in a particular month
    */
    public function _weeksInMonth($month=null,$year=null){
        if( null==($year) ) {
            $year =  date("Y",time());
        }
        if(null==($month)) {
            $month = date("m",time());
        }
        // find number of days in this month
        $daysInMonths = $this->_daysInMonth($month,$year);
        $numOfweeks = ($daysInMonths%7==0?0:1) + intval($daysInMonths/7);
        $monthEndingDay= date('N',strtotime($year.'-'.$month.'-'.$daysInMonths));
        $monthStartDay = date('N',strtotime($year.'-'.$month.'-01'));
        if($monthEndingDay<$monthStartDay){
            $numOfweeks++;
        }
        return $numOfweeks;
    }
    /**
    * calculate number of days in a particular month
    */
    public function _daysInMonth($month=null,$year=null){
        if(null==($year))
            $year =  date("Y",time());
        if(null==($month))
            $month = date("m",time());
        return date('t',strtotime($year.'-'.$month.'-01'));
    }
}
$calendar = new Calendar();
$calendar->devicerpi = $devicerpi;
$calendar->devicesByDay = $calendar_devices_by_day;
$gps_perf_t0 = microtime(true);
echo $calendar->show();
$gps_perf['calendar_html'] = microtime(true) - $gps_perf_t0;

// Keep map navigation below the selected calendar date.
$map_parameters = http_build_query(array(
    'year' => $year,
    'month' => sprintf('%02d', (int)$month),
    'day' => sprintf('%02d', (int)$day),
    'devicerpi' => $devicerpi,
), '', '&amp;');
$live_link = '';
if ($devicerpi !== '' && isset($gps_devices[$devicerpi])) {
    $live_url = 'live.php?' . http_build_query(array('device' => $devicerpi), '', '&');
    $live_link = ' | <a href="' . htmlspecialchars($live_url, ENT_QUOTES, 'UTF-8') .
        '" target="_blank" rel="noopener noreferrer">Sledovať LIVE</a>';
}
echo '<div class="gps-map-action"><a href="osm.php?'.$map_parameters.'" target="_blank" rel="noopener noreferrer">Zobraziť trasu na mape</a>'.$live_link.'</div>';

############################################
################# KALENDAR #################
############################################

 $WEB_HEADER="
<div class=\"gps-data-scroll\"><table class=\"gps-data-table\" align=\"center\" border=\"1\" cellpadding=\"0\" cellspacing=\"0\">
 <tr>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>ID</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Súradnice</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Nadm. výška</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Rýchlosť</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Smer</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Satelity</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Čas</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Miesto</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Vozidlo</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>GPS</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Network</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Signal</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>Operator</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>CellID</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>BTS adresa</b></font></td>
 </tr>

 <tr>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\">><font color=\"00FAAA\"><b>[Lat / Lon]</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>[m.n.m.]</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>[km/h]</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>[stav]</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"><font color=\"00FAAA\"><b>[Home / Roaming]</b></font></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
  <td bgcolor=\"#000000\" align=\"center\"></td>
 </tr>

";
 $WEB_MIDDLE="";
 $WEB_FOOTER="</table></div>\n\n";

 $address_cache = array();
 $gps_perf_rows_t0 = microtime(true);
 for ($i = 1; $i <= $tracking_list_db_row; $i++) {
  $entries = mysqli_fetch_array ($tracking_list_db, MYSQLI_ASSOC);

  $direction='---';
  if (($entries['direction'] >   '0') and ($entries['direction'] <  '45' )) { $direction='S';}
  if (($entries['direction'] >  '46') and ($entries['direction'] < '125' )) { $direction='V';}
  if (($entries['direction'] > '126') and ($entries['direction'] < '225' )) { $direction='J';}
  if (($entries['direction'] > '226') and ($entries['direction'] < '275' )) { $direction='Z';}
  if (($entries['direction'] > '276') and ($entries['direction'] < '366' )) { $direction='S';}

  $bgmiesto='#ffffff';

############################################
############## GPS TO ADDRESS ##############
############################################
  $has_gps_position = ((int)($entries['gps_valid'] ?? 1) === 1
      && is_numeric($entries['lat']) && is_numeric($entries['lon'])
      && ((float)$entries['lat'] != 0.0 || (float)$entries['lon'] != 0.0)
      && (float)$entries['lat'] >= -90 && (float)$entries['lat'] <= 90
      && (float)$entries['lon'] >= -180 && (float)$entries['lon'] <= 180);

  if ($has_gps_position) {
   $GET_LAT=substr($entries['lat'],0,7);
   $GET_LON=substr($entries['lon'],0,7);
   $key=$GET_LAT.'_'.$GET_LON;
   if (isset($address_cache[$key])) {
    $gps_perf_address_cache_hits++;
    $miesto=$address_cache[$key];
   } else {
    $gps_perf_address_misses++;
    $gps_perf_addr_t0 = microtime(true);
    $sql="SELECT miesto FROM $MySQL_table3 WHERE lat LIKE '$GET_LAT%' AND lon LIKE '$GET_LON%' AND status='OK' LIMIT 1";
    $res=mysqli_query($spojenie,$sql);
    $gps_perf_address_queries++;
    if(mysqli_num_rows($res)==1){
     $row=mysqli_fetch_assoc($res);
     $miesto=$row['miesto'];
    } else {
     $miesto="- - -";
     $url="https://api.geoapify.com/v1/geocode/reverse?type=street&format=xml&lat=".$entries['lat']."&lon=".$entries['lon']."&apiKey=".$GAPIKEY;
     $gps_perf_address_log_writes++;
     file_put_contents("get_url.txt", $url."\n", FILE_APPEND);
    }
    $address_cache[$key]=$miesto;
    $gps_perf_address_seconds += microtime(true) - $gps_perf_addr_t0;
   }
  } else {
   $miesto = "- - -";
  }
############################################
############## GPS TO ADDRESS ##############
############################################

  // Database speed is already stored in km/h; keep the full numeric value.
  $SPD = (float)($entries['spd'] ?? 0);
  if ($SPD < 3) {$SPD = 0;}

  $lat_last=$entries['lat'];
  $lon_last=$entries['lon'];

  // Resolve the vehicle name once from the device lookup table.
  $SPZ = htmlspecialchars($gps_devices[$entries['devicerpi']] ?? $entries['devicerpi'], ENT_QUOTES, 'UTF-8');

  $network=$entries['creg'];
  switch ($network) {
   case "0":
    $network="GSM Not Registered";
    break;


   case "1":
    $network="Home";
    break;

   case "5":
    $network='Roaming';
    break;
  }


  $gps_valid=$entries['gps_valid'];
  switch ($gps_valid) {
   case "0":
    $gps_valid="no GPS";
    break;

   case "1":
    $gps_valid='OK';
    break;
  }


  if (($entries['csq'] > '0')  and ($entries['csq'] <  '10' )) { $csq='Veľmi slabý signál';}
  if (($entries['csq'] > '9') and ($entries['csq'] <  '15' )) { $csq='Slabší signál';}
  if (($entries['csq'] > '14') and ($entries['csq'] <  '20' )) { $csq='Dobrý signál';}
  if (($entries['csq'] > '19') and ($entries['csq'] <  '26' )) { $csq='Veľmi dobrý signál';}
  if (($entries['csq'] > '25') and ($entries['csq'] <  '35' )) { $csq='Výborný signál';}
  if (($entries['csq'] == '0') or ($entries['csq'] == '99')) { $csq='Neznáma hodnota';}

if (!$has_gps_position) {
 $POS='bez GPS fixu';
} else {
 $POS='<a href="osm.php?id='.$entries['id'].'&amp;lat='.$entries['lat'].'&amp;lon='.$entries['lon'].'&amp;zoom=18" target="_blank" style="text-decoration:none">'.round($entries['lat'],4).' / '.round($entries['lon'],4).'</a>';
}

  $WEB_MIDDLE=$WEB_MIDDLE.' <tr>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$i.'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$POS.'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.round($entries['alt'],3).'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.round($SPD).'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$direction.'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$entries['sat'].'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.gps_display_time($entries['time'] ?? null, $entries).'</td>
  <td bgcolor="'.$bgmiesto.'" align="left">'.$miesto.'</td>
  <td bgcolor="'.$bgmiesto.'" align="left">'.$SPZ.'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$gps_valid.'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$network.'&nbsp;&nbsp;</td>
  <td bgcolor="'.$bgmiesto.'" align="left">'.$entries['csq'].'-'.$csq.'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$entries['mcc'].$entries['mnc'].'</td>
  <td bgcolor="'.$bgmiesto.'" align="center">'.$entries['cellid'].'</td>
  <td bgcolor="'.$bgmiesto.'" align="left">'.$entries['bts_address'].'</td>
 </tr>
'; 

 }
 $gps_perf['gps_rows_render_and_addresses'] = microtime(true) - $gps_perf_rows_t0;
 echo $WEB_HEADER.$WEB_MIDDLE.$WEB_FOOTER;
 echo '<p align="center">
<a href="http://validator.w3.org/check?uri=referer" target="_blank">
 <img src="http://www.w3.org/Icons/valid-html401" alt="Valid HTML 4.01 Transitional" height="31" width="88" border="0">
</a> <br>
';

 $mtime = explode(' ', microtime());
 $totaltime = $mtime[0] + $mtime[1] - $starttime;
 printf ('<font color="000DDA"> Stránka vygenerovaná za %.3f sekundy. </font>', $totaltime);

 // Only show profiling metrics when explicitly requested on the test deployment.
 // Measurements never change SQL or data selection.
 if ($gps_perf_enabled) {
     $gps_perf['address_lookups'] = $gps_perf_address_seconds;
     $gps_perf['gps_row_processing_excluding_lookups'] =
         max(0.0, ($gps_perf['gps_rows_render_and_addresses'] ?? 0) - $gps_perf_address_seconds);
     $gps_perf['total_request'] = microtime(true) - $gps_perf_request_start;

     echo '<section style="max-width:750px;margin:18px auto;padding:14px;background:#fff;border:1px solid #999;font:13px Arial,sans-serif;text-align:left">';
     echo '<h3 style="margin-top:0">GPS – meranie výkonu (test)</h3>';
     echo '<table style="border-collapse:collapse;width:100%"><tr><th align="left">Operácia</th><th align="right">Čas (ms)</th></tr>';
     foreach ($gps_perf as $stage => $seconds) {
         echo '<tr><td style="border-top:1px solid #ddd;padding:5px">'.
             htmlspecialchars($stage, ENT_QUOTES, 'UTF-8').
             '</td><td align="right" style="border-top:1px solid #ddd;padding:5px">'.
             number_format($seconds * 1000, 2, '.', ' ').
             '</td></tr>';
     }
     echo '</table>';
     echo '<p style="margin-bottom:0">Tabuľka: '.
         htmlspecialchars($MySQL_table, ENT_QUOTES, 'UTF-8').
         ' | Všetky body za deň: '.(int)$tracking_list_db_row_total.
         ' | Načítané po vzorkovaní: '.(int)$tracking_list_db_row.
         ' | Krok: '.(int)$step.
         ' | Kalendár (skupiny): '.(int)$gps_perf_calendar_rows.
         ' | Adresy: '.(int)$gps_perf_address_queries.' SQL, '.
         (int)$gps_perf_address_cache_hits.' cache hits, '.
         (int)$gps_perf_address_misses.' misses, '.
         (int)$gps_perf_address_log_writes.' zápisov do logu.</p>';
     echo '</section>';
 }

mysqli_close($spojenie);
?>

</body>
</html>
