---
trigger: always_on
description: "Memory & CPU Load Safety Gate"
---
# Rule: memory-safe-gate
Author: Danish Qamar <danqam@gmail.com>

## Memory & CPU Load Safety Gate
Before running any build, test, migration, or Docker command, run the OS-appropriate check in the terminal and wait until at least **4000 MB of RAM is available** and **CPU load is below 90%**:

- **Linux (bash):**
  `while avail=$(free -m | awk '/^Mem:/{print $7}'); load=$(awk -v c=$(nproc) '{printf "%d", ($1/c)*100}' /proc/loadavg); [ "$avail" -lt 4000 ] || [ "$load" -ge 90 ]; do echo "High load, waiting 30s (RAM avail: ${avail}MB, CPU load: ${load}%)..."; sleep 30; done`

- **Windows (PowerShell):**
  `while ($true) { $m = [math]::Floor((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1024); $c = [int]((Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average); if ($m -ge 4000 -and $c -lt 90) { break }; Write-Host "High load, waiting 30s (RAM avail: ${m}MB, CPU load: ${c}%)..."; Start-Sleep -Seconds 30 }`
