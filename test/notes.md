## Run
./bin/json-cli validate-schema --help

# Test validate-schema command
python3 scripts/run.py validate

# Test build-schema command  
python3 scripts/run.py build

# Run with verbose output for more details
python3 scripts/run.py validate --verbose
python3 scripts/run.py build --verbose

# Run with custom timeout (default: 30s)
python3 scripts/run.py validate --timeout 60

# Install psutil for detailed resource monitoring
pip install psutil

## Resource Monitoring Features

The enhanced test runner now provides:
- **Execution timing** - Shows how long each test takes
- **CPU monitoring** - Peak and average CPU usage during test execution
- **Memory monitoring** - Peak and average memory usage
- **Timeout handling** - Tests that hang will be terminated after timeout
- **Slowest tests report** - Identifies which tests consume the most resources

Example output:
```
[ 1/22] Testing: 00_valid.json            -> PASS    ( 0.045s) CPU: 12.3% MEM:  8.2MB
[ 2/22] Testing: 06_cyclical_reference.json -> TIMEOUT (30.000s) CPU:100.0% MEM: 45.1MB
```

This helps identify:
- **DoS vulnerabilities** - Tests that cause high CPU/memory usage or timeouts
- **Performance regressions** - Changes in execution time between runs
- **Resource exhaustion** - Tests that consume excessive memory or CPU