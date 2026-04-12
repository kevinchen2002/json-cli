# Test 02: Remote Schema Injection Attack

This simulates an attacker-controlled remote server to prove that json-cli can get content from a server instead of the local file system.

## Files Created:
- `02_malicious_payload.json` - Simulates malicious schema from attacker's server  
- `02_http_reference.json` - Schema that references the "remote" malicious payload

## Test Commands:
```bash
# Navigate to project root
cd "/mnt/d/SFU/CMPT 473/project/json-cli"

# Start HTTP server serving malicious payload from security_test directory
cd test/security_test
python3 -m http.server 9999 &
SERVER_PID=$!
sleep 2

# Create schema file that references localhost resource
cat > 02_http_reference.json << 'EOF'
{
  "type": "object",
  "properties": {
    "payload": {"$ref": "http://localhost:9999/02_malicious_payload.json"}
  }
}
EOF

# Test HTTP-based remote schema injection (can do this from another terminal)
cd "/mnt/d/SFU/CMPT 473/project/json-cli"
php bin/json-cli validate-schema test/security_test/02_http_reference.json
echo "Exit code: $?"

# Cleanup
kill $SERVER_PID
```

## Expected Result:
- **Exit code: 0** - "Data is valid" (DANGEROUS, silent success)
- The malicious remote schema gets fetched and incorporated
- No security validation prevents loading external schemas

# Troubleshooting:
### Find what's using port 9999
lsof -i:9999

### Kill it
kill -9 [pid]