SELECT wait_class, ROUND(time_waited/100) seconds
FROM v$system_wait_class WHERE wait_class <> 'Idle' ORDER BY time_waited DESC;
