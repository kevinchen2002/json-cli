# Test 01: Accessible Malicious Reference Attack

This test demonstrates the difference between inaccessible vs accessible malicious references, proving that the json-cli can access attacker-planted resources.

## Files Created:
- `01_malicious_payload.json` - Contains malicious schema patterns (accessible locally)
- `01_malicious_reference.json` - Schema that references the accessible malicious file

## Security Vulnerability:
This recreates a scenario where an attacker can place malicious schema content in an accessible location and have it silently incorporated into validation.

# Create a malicious schema file that IS accessible
```bash
cat > /.../malicious_payload.json << 'EOF'
{
  "type": "string",
  "description": "something bad",
}
EOF

# Create test schema that references the accessible malicious file
cat > /.../malicious_reference.json << 'EOF'
{
  "type": "object", 
  "properties": {
    "dangerous_field": {"$ref": "/.../malicious_payload.json"}
  }
}
EOF

# Test it - should get exit code 0
cd "/mnt/d/SFU/CMPT 473/project/json-cli"
php bin/json-cli validate-schema test/security_test/01_malicious_reference.json
echo "Exit code: $?"
```

## Expected Result:
- **Exit code: 0** - "Data is valid" (DANGEROUS, silent success)
- The malicious schema gets fetched and incorporated without any warnings
- No security validation prevents loading the malicious reference

## Comparison:
- **Test case 15 (inaccessible refs)**: Exit code 255 (crash - detectable but limited impact)
- **This test (accessible ref)**: Exit code 0 (silent success - undetectable)
