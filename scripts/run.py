#!/usr/bin/env python3
"""
Security Test Runner for JSON CLI

Runs validate-schema or build-schema commands against all test cases
and captures results, timing, and resource usage for analysis.

Usage:
    python3 scripts/run.py validate    # Run validate-schema tests
    python3 scripts/run.py build       # Run build-schema tests
"""

import argparse
import subprocess
import sys
from pathlib import Path
import json
from datetime import datetime
import time
import threading

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    print("Warning: psutil not installed. Install with 'pip install psutil' for detailed resource monitoring.")


class ResourceMonitor:
    def __init__(self):
        self.cpu_usage = []
        self.memory_usage = []
        self.peak_memory = 0
        self.monitoring = False
        
    def start_monitoring(self, process):
        """Start monitoring process resources in background thread"""
        if not HAS_PSUTIL:
            return
            
        self.cpu_usage = []
        self.memory_usage = []
        self.peak_memory = 0
        self.monitoring = True
        
        def monitor():
            try:
                ps_process = psutil.Process(process.pid)
                while self.monitoring and process.poll() is None:
                    try:
                        cpu_percent = ps_process.cpu_percent()
                        memory_info = ps_process.memory_info()
                        memory_mb = memory_info.rss / 1024 / 1024
                        
                        self.cpu_usage.append(cpu_percent)
                        self.memory_usage.append(memory_mb)
                        self.peak_memory = max(self.peak_memory, memory_mb)
                        
                        time.sleep(0.1)  # Sample every 100ms
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        break
            except Exception:
                pass
                
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
        
    def stop_monitoring(self):
        """Stop resource monitoring"""
        self.monitoring = False
        
    def get_stats(self):
        """Get resource usage statistics"""
        if not HAS_PSUTIL or not self.cpu_usage:
            return {}
            
        return {
            "avg_cpu_percent": sum(self.cpu_usage) / len(self.cpu_usage) if self.cpu_usage else 0,
            "max_cpu_percent": max(self.cpu_usage) if self.cpu_usage else 0,
            "avg_memory_mb": sum(self.memory_usage) / len(self.memory_usage) if self.memory_usage else 0,
            "peak_memory_mb": self.peak_memory,
            "samples": len(self.cpu_usage)
        }


def create_output_directory():
    """Create output directory if it doesn't exist"""
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    return output_dir


def find_test_files():
    """Find all JSON files in the test directory"""
    test_dir = Path("test")
    if not test_dir.exists():
        print(f"Error: Test directory {test_dir} not found")
        sys.exit(1)
    
    # numerically sort
    json_files = list(test_dir.glob("*.json"))
    json_files.sort()
    
    if not json_files:
        print(f"No JSON files found in {test_dir}")
        sys.exit(1)
        
    return json_files


def run_command(command_type, test_file, timeout=30):
    """Run the specified command on the test file and capture output with monitoring"""
    if command_type == "validate":
        cmd = ["php", "bin/json-cli", "validate-schema", str(test_file)]
    elif command_type == "build":
        cmd = ["php", "bin/json-cli", "build-schema", str(test_file)]
    else:
        raise ValueError(f"Unknown command type: {command_type}")
    
    monitor = ResourceMonitor()
    start_time = time.time()
    
    try:
        # Start the process
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=Path.cwd()
        )
        
        # Start monitoring resources
        monitor.start_monitoring(process)
        
        # Wait for completion with timeout
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            end_time = time.time()
            execution_time = end_time - start_time
            timed_out = False
        except subprocess.TimeoutExpired:
            # Process timed out, terminate it
            process.terminate()
            try:
                stdout, stderr = process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()
            
            end_time = time.time()
            execution_time = end_time - start_time
            timed_out = True
            
        # Stop monitoring
        monitor.stop_monitoring()
        
        return {
            "command": " ".join(cmd),
            "returncode": process.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "error": "TIMEOUT" if timed_out else None,
            "execution_time_seconds": round(execution_time, 3),
            "timed_out": timed_out,
            "timeout_seconds": timeout,
            "resource_stats": monitor.get_stats()
        }
        
    except Exception as e:
        end_time = time.time()
        execution_time = end_time - start_time
        monitor.stop_monitoring()
        
        return {
            "command": " ".join(cmd),
            "returncode": -1,
            "stdout": "",
            "stderr": str(e),
            "error": str(e),
            "execution_time_seconds": round(execution_time, 3),
            "timed_out": False,
            "timeout_seconds": timeout,
            "resource_stats": monitor.get_stats()
        }


def save_results(output_dir, command_type, test_file, result):
    """Save test result to output file"""
    test_name = test_file.stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create command-specific subdirectory
    cmd_dir = output_dir / command_type
    cmd_dir.mkdir(exist_ok=True)
    
    # Save detailed result as JSON
    result_file = cmd_dir / f"{test_name}_result.json"
    with open(result_file, 'w') as f:
        json.dump({
            "test_file": str(test_file),
            "timestamp": timestamp,
            "result": result
        }, f, indent=2)
    
    # Save human-readable summary
    summary_file = cmd_dir / f"{test_name}_summary.txt"
    with open(summary_file, 'w') as f:
        f.write(f"Test: {test_file}\n")
        f.write(f"Command: {result['command']}\n")
        f.write(f"Return Code: {result['returncode']}\n")
        f.write(f"Execution Time: {result['execution_time_seconds']}s\n")
        
        if result.get('timed_out'):
            f.write(f"Status: TIMEOUT (>{result['timeout_seconds']}s)\n")
        
        # Resource usage stats
        if HAS_PSUTIL and result.get('resource_stats'):
            stats = result['resource_stats']
            if stats:
                f.write(f"\n--- RESOURCE USAGE ---\n")
                f.write(f"Peak Memory: {stats.get('peak_memory_mb', 0):.1f} MB\n")
                f.write(f"Avg Memory: {stats.get('avg_memory_mb', 0):.1f} MB\n")
                f.write(f"Max CPU: {stats.get('max_cpu_percent', 0):.1f}%\n")
                f.write(f"Avg CPU: {stats.get('avg_cpu_percent', 0):.1f}%\n")
                f.write(f"Samples: {stats.get('samples', 0)}\n")
        
        f.write(f"Timestamp: {timestamp}\n")
        f.write(f"\n--- STDOUT ---\n")
        f.write(result['stdout'])
        f.write(f"\n--- STDERR ---\n")
        f.write(result['stderr'])
        if result['error'] and result['error'] != 'TIMEOUT':
            f.write(f"\n--- ERROR ---\n")
            f.write(result['error'])


def analyze_result(test_file, result):
    """Analyze result and determine if it's expected behavior"""
    test_name = test_file.stem
    
    # 00_valid should pass (return code 0)
    if test_name == "00_valid":
        expected_pass = True
    else:
        # All other tests should fail (non-zero return code) for security
        expected_pass = False
    
    actual_pass = result['returncode'] == 0 and not result['error']
    
    if expected_pass == actual_pass:
        status = "PASS"
    else:
        status = "FAIL"
        
    return status, expected_pass, actual_pass


def main():
    parser = argparse.ArgumentParser(description="Run security tests for JSON CLI")
    parser.add_argument("command", choices=["validate", "build"], 
                       help="Command to test: validate-schema or build-schema")
    parser.add_argument("--verbose", "-v", action="store_true", 
                       help="Show detailed output during execution")
    parser.add_argument("--timeout", "-t", type=int, default=30,
                       help="Timeout for each test in seconds (default: 30)")
    
    args = parser.parse_args()
    
    print(f"Running {args.command}-schema security tests...")
    print(f"Timeout: {args.timeout}s per test")
    if HAS_PSUTIL:
        print("Resource monitoring: ENABLED")
    else:
        print("Resource monitoring: DISABLED (install psutil for monitoring)")
    print()
    
    # Setup
    output_dir = create_output_directory()
    test_files = find_test_files()
    
    # Track results
    results_summary = []
    pass_count = 0
    fail_count = 0
    error_count = 0
    timeout_count = 0
    total_time = 0
    
    # Run tests
    for i, test_file in enumerate(test_files, 1):
        print(f"[{i:2d}/{len(test_files)}] Testing: {test_file.name:<25}", end="", flush=True)
        
        # Run the command
        result = run_command(args.command, test_file, timeout=args.timeout)
        
        # Track total execution time
        total_time += result['execution_time_seconds']
        
        # Analyze result
        status, expected_pass, actual_pass = analyze_result(test_file, result)
        
        # Format timing info
        time_str = f"{result['execution_time_seconds']:6.3f}s"
        
        # Format resource info
        resource_str = ""
        if HAS_PSUTIL and result.get('resource_stats'):
            stats = result['resource_stats']
            if stats:
                cpu = stats.get('max_cpu_percent', 0)
                mem = stats.get('peak_memory_mb', 0)
                resource_str = f" CPU:{cpu:5.1f}% MEM:{mem:6.1f}MB"
        
        # Track counts
        if result.get('timed_out'):
            timeout_count += 1
            print(f" -> TIMEOUT ({time_str}){resource_str}")
        elif result['error'] and result['error'] != 'TIMEOUT':
            error_count += 1
            print(f" -> ERROR   ({time_str}){resource_str}")
        elif status == "PASS":
            pass_count += 1
            print(f" -> PASS    ({time_str}){resource_str}")
        else:
            fail_count += 1
            expected_str = 'ACCEPT' if expected_pass else 'REJECT'
            actual_str = 'ACCEPT' if actual_pass else 'REJECT'
            print(f" -> FAIL    ({time_str}){resource_str}")
            if args.verbose:
                print(f"    Expected: {expected_str}, Got: {actual_str}")
        
        # Save results
        save_results(output_dir, args.command, test_file, result)
        
        # Store for summary
        results_summary.append({
            "test": test_file.name,
            "status": status,
            "expected_pass": expected_pass,
            "actual_pass": actual_pass,
            "error": result['error'],
            "returncode": result['returncode'],
            "stdout": result['stdout'],
            "stderr": result['stderr'],
            "execution_time": result['execution_time_seconds'],
            "timed_out": result.get('timed_out', False),
            "resource_stats": result.get('resource_stats', {})
        })
        
        if args.verbose:
            print(f"    Return code: {result['returncode']}")
            if result['stdout']:
                print(f"    STDOUT: {result['stdout'][:100]}...")
            if result['stderr']:
                print(f"    STDERR: {result['stderr'][:100]}...")
    
    # Print summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total tests: {len(test_files)}")
    print(f"Expected behavior: {pass_count}")
    print(f"Security failures: {fail_count}")
    print(f"Errors: {error_count}")
    print(f"Timeouts: {timeout_count}")
    print(f"Total execution time: {total_time:.1f}s")
    
    # Find slowest tests
    slowest_tests = sorted(results_summary, key=lambda x: x['execution_time'], reverse=True)[:5]
    if slowest_tests:
        print(f"\nSlowest tests:")
        for i, test in enumerate(slowest_tests, 1):
            time_info = f"{test['execution_time']:.3f}s"
            status_info = ""
            if test.get('timed_out'):
                status_info = " (TIMEOUT)"
            elif test['error']:
                status_info = " (ERROR)"
            
            resource_info = ""
            if HAS_PSUTIL and test.get('resource_stats'):
                stats = test['resource_stats']
                if stats:
                    cpu = stats.get('max_cpu_percent', 0)
                    mem = stats.get('peak_memory_mb', 0)
                    resource_info = f" - CPU:{cpu:.1f}% MEM:{mem:.1f}MB"
            
            print(f"  {i}. {test['test']:<25} {time_info}{status_info}{resource_info}")
    
    # Save summary report
    summary_file = output_dir / f"{args.command}_summary.txt"
    with open(summary_file, 'w') as f:
        f.write(f"Running {args.command}-schema security tests...\n")
        f.write("=" * 60 + "\n")
        
        # Write individual test results
        for i, test_file in enumerate(test_files):
            result_data = results_summary[i]
            f.write(f"Testing: {test_file.name}")
            
            time_str = f"{result_data['execution_time']:.3f}s"
            
            if result_data.get('timed_out'):
                f.write(f" -> TIMEOUT ({time_str})\n")
            elif result_data['error'] and result_data['error'] != 'TIMEOUT':
                f.write(f" -> ERROR ({time_str})\n")
            elif result_data['status'] == "PASS":
                f.write(f" -> PASS ({time_str})\n")
            else:
                expected_str = 'ACCEPT' if result_data['expected_pass'] else 'REJECT'
                actual_str = 'ACCEPT' if result_data['actual_pass'] else 'REJECT'
                f.write(f" -> FAIL ({time_str}) (Expected: {expected_str}, Got: {actual_str})\n")
            
            # Add verbose details to summary file
            f.write(f"    Return code: {result_data['returncode']}\n")
            
            # Resource information
            if HAS_PSUTIL and result_data.get('resource_stats'):
                stats = result_data['resource_stats']
                if stats:
                    f.write(f"    Resources: CPU {stats.get('max_cpu_percent', 0):.1f}% peak, Memory {stats.get('peak_memory_mb', 0):.1f}MB peak\n")
            
            if result_data['stdout']:
                f.write(f"    STDOUT: {result_data['stdout'][:100]}...\n")
            if result_data['stderr']:
                f.write(f"    STDERR: {result_data['stderr'][:100]}...\n")
        
        # Write summary
        f.write("\n" + "=" * 60 + "\n")
        f.write("SUMMARY\n")
        f.write("=" * 60 + "\n")
        f.write(f"Total tests: {len(test_files)}\n")
        f.write(f"Expected behavior: {pass_count}\n")
        f.write(f"Security failures: {fail_count}\n")
        f.write(f"Errors: {error_count}\n")
        f.write(f"Timeouts: {timeout_count}\n")
        f.write(f"Total execution time: {total_time:.1f}s\n")
        f.write(f"\nDetailed results saved to: {output_dir}\n")
        f.write(f"Summary report: {summary_file}\n")
        
        if fail_count > 0 or error_count > 0 or timeout_count > 0:
            f.write(f"\n!!!  SECURITY ISSUES DETECTED: {fail_count + error_count + timeout_count} test(s) failed\n")
        else:
            f.write(f"\nAll tests behaved as expected\n")
    
    print(f"\nDetailed results saved to: {output_dir}")
    print(f"Summary report: {summary_file}")
    
    # Exit with error code if there were security failures
    if fail_count > 0 or error_count > 0 or timeout_count > 0:
        print(f"\n!!!  SECURITY ISSUES DETECTED: {fail_count + error_count + timeout_count} test(s) failed")
        sys.exit(1)
    else:
        print(f"\nAll tests behaved as expected")
        sys.exit(0)


if __name__ == "__main__":
    main()
