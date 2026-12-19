SELECT df.tablespace_name, ROUND(df.bytes/1024/1024/1024,1) size_gb,
       ROUND(100*(df.bytes-NVL(fs.bytes,0))/df.bytes,1) used_pct
FROM (SELECT tablespace_name, SUM(bytes) bytes FROM dba_data_files GROUP BY tablespace_name) df
LEFT JOIN (SELECT tablespace_name, SUM(bytes) bytes FROM dba_free_space GROUP BY tablespace_name) fs
  ON df.tablespace_name = fs.tablespace_name ORDER BY used_pct DESC;
