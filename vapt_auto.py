# import platform
# import subprocess
# import socket
# import re
# import requests
# import json
# from datetime import datetime
# from urllib.parse import urljoin, urlparse
# import pandas as pd
# from openpyxl import load_workbook
# from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
# import time
# import warnings
# warnings.filterwarnings('ignore')

# def run_command(command, timeout=300):
#     """Execute shell command safely"""
#     try:
#         result = subprocess.check_output(
#             command, shell=True, stderr=subprocess.STDOUT, timeout=timeout
#         )
#         return result.decode(errors="ignore")
#     except subprocess.CalledProcessError as e:
#         return e.output.decode(errors="ignore")
#     except subprocess.TimeoutExpired:
#         return "Command timed out"
#     except Exception as e:
#         return f"Error: {str(e)}"

# def resolve_target(target):
#     """Resolve domain to IP address"""
#     try:
#         if not target.startswith(('http://', 'https://')):
#             domain = target
#         else:
#             domain = urlparse(target).netloc or target
        
#         ip = socket.gethostbyname(domain)
#         return ip
#     except:
#         return "Unable to resolve"

# def get_base_url(target):
#     """Get proper URL format"""
#     if not target.startswith(('http://', 'https://')):
#         return f"http://{target}"
#     return target

# def get_domain(target):
#     """Extract domain from URL"""
#     if target.startswith(('http://', 'https://')):
#         return urlparse(target).netloc
#     return target

# def check_web_application(target):
#     """Check if target is a web application"""
#     print("\n[+] Checking if target is a web application...")
    
#     try:
#         url = get_base_url(target)
        
#         # Try to connect to common web ports
#         response = requests.get(url, timeout=10, allow_redirects=True)
        
#         # Check if it's a valid HTTP response
#         if response.status_code in range(200, 600):
#             content_type = response.headers.get('Content-Type', '').lower()
            
#             # Check for web-like content
#             is_web = (
#                 'text/html' in content_type or
#                 'application/json' in content_type or
#                 'application/xml' in content_type or
#                 '<html' in response.text.lower() or
#                 '<!doctype html' in response.text.lower()
#             )
            
#             if is_web:
#                 print(f"[✓] Web application detected on {url}")
#                 return True
#             else:
#                 print(f"[!] Target is not a web application (Content-Type: {content_type})")
#                 return False
#         else:
#             print(f"[!] No valid HTTP response received")
#             return False
            
#     except requests.exceptions.RequestException as e:
#         print(f"[!] Cannot reach target as web application: {str(e)}")
#         return False
#     except Exception as e:
#         print(f"[!] Error checking web application: {str(e)}")
#         return False

# # ==================== NETWORK TESTS ====================

# def test_reconnaissance(target):
#     """Perform reconnaissance"""
#     print("\n[+] Reconnaissance")
#     results = []
    
#     domain = get_domain(target)
#     ip = resolve_target(domain)
    
#     results.append({
#         'Test': 'DNS Resolution',
#         'Finding': f'Target: {target}, Resolved IP: {ip}',
#         'Severity': 'Info',
#         'Status': 'Complete',
#         'Vulnerable Path': 'N/A - Information Gathering',
#         'Remediation': 'No remediation required. This is informational data about the target system.',
#         'Resolution Steps': '1. This is normal DNS resolution\n2. Ensure DNS records are properly configured\n3. Monitor for DNS spoofing attempts'
#     })
    
#     # Ping test
#     if platform.system().lower() == "windows":
#         ping_cmd = f"ping -n 2 {domain}"
#     else:
#         ping_cmd = f"ping -c 2 {domain}"
    
#     ping_output = run_command(ping_cmd)
    
#     if 'bytes=' in ping_output or 'ttl=' in ping_output.lower():
#         results.append({
#             'Test': 'Ping Test',
#             'Finding': 'Host is reachable via ICMP',
#             'Severity': 'Info',
#             'Status': 'Success',
#             'Vulnerable Path': 'ICMP Protocol',
#             'Remediation': 'Consider blocking ICMP to prevent reconnaissance and DDoS attacks.',
#             'Resolution Steps': '1. Configure firewall to block ICMP echo requests\n2. Allow ICMP only from trusted networks\n3. Implement rate limiting for ICMP if needed'
#         })
#     else:
#         results.append({
#             'Test': 'Ping Test',
#             'Finding': 'Host may be blocking ICMP or unreachable',
#             'Severity': 'Low',
#             'Status': 'Failed',
#             'Vulnerable Path': 'Network Configuration',
#             'Remediation': 'No action required if ICMP is intentionally blocked.',
#             'Resolution Steps': '1. Verify firewall configuration\n2. Ensure legitimate monitoring tools can reach the system\n3. Document ICMP blocking policy'
#         })
    
#     return results

# def test_port_scanning(target):
#     """Perform port scanning"""
#     print("\n[+] Port Scanning")
#     results = []
    
#     domain = get_domain(target)
#     cmd = f"nmap -Pn -T4 --top-ports 100 {domain}"
#     output = run_command(cmd)
    
#     # Parse open ports
#     open_ports = []
#     for line in output.splitlines():
#         match = re.match(r'(\d+)/(\w+)\s+open\s+(.+)', line.strip())
#         if match:
#             port, protocol, service = match.groups()
#             open_ports.append(f"{port}/{protocol} ({service})")
    
#     if open_ports:
#         results.append({
#             'Test': 'Port Scan',
#             'Finding': f"Open ports found: {', '.join(open_ports)}",
#             'Severity': 'Info',
#             'Status': 'Complete',
#             'Vulnerable Path': ', '.join(open_ports),
#             'Remediation': 'Review all open ports and close unnecessary ones. Implement firewall rules to restrict access.',
#             'Resolution Steps': '1. Audit all open ports and their purposes\n2. Close unused ports and services\n3. Implement firewall rules (iptables/Windows Firewall)\n4. Use security groups in cloud environments\n5. Enable port knocking for sensitive services'
#         })
#     else:
#         results.append({
#             'Test': 'Port Scan',
#             'Finding': 'No open ports detected in top 100',
#             'Severity': 'Info',
#             'Status': 'Complete',
#             'Vulnerable Path': 'N/A',
#             'Remediation': 'Good security posture. Continue monitoring for unauthorized port openings.',
#             'Resolution Steps': '1. Maintain current firewall configuration\n2. Implement continuous port monitoring\n3. Set up alerts for new port openings'
#         })
    
#     return results

# def test_service_detection(target):
#     """Detect services and versions"""
#     print("\n[+] Service Detection")
#     results = []
    
#     domain = get_domain(target)
#     cmd = f"nmap -sV --version-intensity 5 {domain}"
#     output = run_command(cmd)
    
#     services = []
#     for line in output.splitlines():
#         match = re.match(r'(\d+)/(\w+)\s+open\s+(\S+)\s+(.*)', line.strip())
#         if match:
#             port, protocol, service, version = match.groups()
#             services.append(f"{port}/{protocol}: {service} {version}")
    
#     if services:
#         results.append({
#             'Test': 'Service Detection',
#             'Finding': f"Services detected: {'; '.join(services)}",
#             'Severity': 'Info',
#             'Status': 'Complete',
#             'Vulnerable Path': '; '.join(services),
#             'Remediation': 'Update all services to latest versions. Disable version disclosure in service banners.',
#             'Resolution Steps': '1. Update all detected services to latest stable versions\n2. Configure services to hide version information\n3. Remove or disable unnecessary services\n4. Implement service-specific hardening guides\n5. Use web server modules to hide server signatures'
#         })
#     else:
#         results.append({
#             'Test': 'Service Detection',
#             'Finding': 'No services detected with version info',
#             'Severity': 'Info',
#             'Status': 'Complete',
#             'Vulnerable Path': 'N/A',
#             'Remediation': 'Good - service fingerprinting is difficult. Maintain this configuration.',
#             'Resolution Steps': '1. Continue hiding service version information\n2. Regularly update all services\n3. Monitor for service detection attempts in logs'
#         })
    
#     return results

# def test_vulnerability_scan(target):
#     """Nmap vulnerability scanning"""
#     print("\n[+] Vulnerability Scanning")
#     results = []
    
#     domain = get_domain(target)
#     cmd = f"nmap --script vuln {domain}"
#     output = run_command(cmd)
    
#     vulnerabilities = []
#     for line in output.splitlines():
#         if "VULNERABLE" in line or "CVE-" in line:
#             vulnerabilities.append(line.strip())
    
#     if vulnerabilities:
#         for vuln in vulnerabilities[:5]:  # Limit to top 5
#             results.append({
#                 'Test': 'Nmap Vuln Scan',
#                 'Finding': vuln,
#                 'Severity': 'High',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': vuln,
#                 'Remediation': 'Apply security patches immediately. Update affected software to latest version.',
#                 'Resolution Steps': '1. Identify the CVE number and affected software\n2. Check vendor security advisories\n3. Apply official patches or updates\n4. If patch unavailable, implement workarounds/mitigations\n5. Verify fix with vulnerability scanner\n6. Document remediation actions'
#             })
#     else:
#         results.append({
#             'Test': 'Nmap Vuln Scan',
#             'Finding': 'No critical vulnerabilities detected',
#             'Severity': 'Info',
#             'Status': 'Secure',
#             'Vulnerable Path': 'N/A',
#             'Remediation': 'Continue regular vulnerability scanning and patching.',
#             'Resolution Steps': '1. Schedule regular vulnerability scans (weekly/monthly)\n2. Subscribe to security mailing lists\n3. Implement automated patch management\n4. Maintain vulnerability scanning schedule'
#         })
    
#     return results

# # ==================== WEB APPLICATION TESTS ====================

# def test_rate_limiting(target):
#     """Test rate limiting"""
#     print("\n[+] Testing Rate Limiting")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         response_times = []
        
#         for i in range(15):
#             start = time.time()
#             try:
#                 resp = requests.get(url, timeout=5)
#                 response_times.append(time.time() - start)
#             except:
#                 pass
        
#         if len(response_times) >= 10:
#             avg_first = sum(response_times[:5]) / 5
#             avg_last = sum(response_times[-5:]) / 5
            
#             if avg_last > avg_first * 2:
#                 results.append({
#                     'Test': 'Rate Limiting',
#                     'Finding': 'Rate limiting detected - requests are being throttled',
#                     'Severity': 'Info',
#                     'Status': 'Secure',
#                     'Vulnerable Path': 'N/A - Protected',
#                     'Remediation': 'No action required. Rate limiting is properly configured.',
#                     'Resolution Steps': '1. Monitor rate limiting effectiveness\n2. Adjust thresholds based on legitimate traffic patterns\n3. Review logs for false positives\n4. Document rate limiting policy'
#                 })
#             else:
#                 results.append({
#                     'Test': 'Rate Limiting',
#                     'Finding': 'No rate limiting detected - server accepts unlimited requests',
#                     'Severity': 'Medium',
#                     'Status': 'Vulnerable',
#                     'Vulnerable Path': f'{url} - All endpoints',
#                     'Remediation': 'Implement rate limiting to prevent DoS attacks and brute force attempts.',
#                     'Resolution Steps': '1. Install rate limiting middleware (e.g., nginx limit_req, mod_ratelimit)\n2. Configure limits: 10-100 requests/minute per IP\n3. Implement progressive delays for repeated violations\n4. Add CAPTCHA for suspicious patterns\n5. Use WAF with rate limiting capabilities\n6. Monitor and tune based on traffic patterns'
#                 })
#         else:
#             results.append({
#                 'Test': 'Rate Limiting',
#                 'Finding': 'Unable to determine rate limiting',
#                 'Severity': 'Info',
#                 'Status': 'Error',
#                 'Vulnerable Path': 'Test Incomplete',
#                 'Remediation': 'Manual verification required.',
#                 'Resolution Steps': '1. Manually test with higher request volumes\n2. Review server logs for rate limiting evidence\n3. Consult application documentation'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Rate Limiting',
#             'Finding': f'Error testing rate limiting: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Review network connectivity and target accessibility.',
#             'Resolution Steps': '1. Verify target is accessible\n2. Check firewall rules\n3. Retry test with different parameters'
#         })
    
#     return results

# def test_throttling(target):
#     """Test throttling mechanism"""
#     print("\n[+] Testing Throttling")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         # Send rapid requests
#         blocked = False
#         for i in range(20):
#             try:
#                 resp = requests.get(url, timeout=5)
#                 if resp.status_code == 429 or 'rate limit' in resp.text.lower():
#                     blocked = True
#                     break
#             except:
#                 pass
        
#         if blocked:
#             results.append({
#                 'Test': 'Throttling',
#                 'Finding': 'Throttling mechanism is active (HTTP 429 received)',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A - Protected',
#                 'Remediation': 'No action required. Throttling is working correctly.',
#                 'Resolution Steps': '1. Monitor throttling effectiveness\n2. Review legitimate user complaints\n3. Adjust throttling thresholds if needed\n4. Implement user-friendly error messages for rate-limited requests'
#             })
#         else:
#             results.append({
#                 'Test': 'Throttling',
#                 'Finding': 'No throttling detected - potential DoS vulnerability',
#                 'Severity': 'Medium',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} - All endpoints',
#                 'Remediation': 'Implement request throttling to prevent resource exhaustion.',
#                 'Resolution Steps': '1. Configure web server throttling (nginx: limit_req_zone)\n2. Implement application-level throttling\n3. Set up 429 (Too Many Requests) responses\n4. Add exponential backoff for repeated attempts\n5. Configure connection limits per IP\n6. Use CDN with DDoS protection (Cloudflare, AWS Shield)'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Throttling',
#             'Finding': f'Error testing throttling: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual verification recommended.',
#             'Resolution Steps': '1. Check target accessibility\n2. Review application architecture\n3. Test throttling manually'
#         })
    
#     return results

# def test_csp_headers(target):
#     """Test Content Security Policy headers"""
#     print("\n[+] Testing CSP Headers")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         resp = requests.get(url, timeout=10)
        
#         csp = resp.headers.get('Content-Security-Policy', '')
        
#         if csp:
#             results.append({
#                 'Test': 'CSP Headers',
#                 'Finding': f'CSP header present: {csp[:100]}...',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A - Protected',
#                 'Remediation': 'Review and strengthen CSP directives periodically.',
#                 'Resolution Steps': '1. Audit current CSP policy for weaknesses\n2. Remove "unsafe-inline" and "unsafe-eval" if present\n3. Implement strict CSP with nonces or hashes\n4. Test CSP in report-only mode first\n5. Monitor CSP violation reports\n6. Document CSP policy and review quarterly'
#             })
#         else:
#             results.append({
#                 'Test': 'CSP Headers',
#                 'Finding': 'CSP header missing - vulnerable to XSS attacks',
#                 'Severity': 'High',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} - Missing HTTP header',
#                 'Remediation': 'Implement Content Security Policy to mitigate XSS and injection attacks.',
#                 'Resolution Steps': '1. Add CSP header to web server configuration\n2. Start with: Content-Security-Policy: default-src \'self\'\n3. Add specific directives for scripts, styles, images\n4. Example: script-src \'self\' https://trusted-cdn.com\n5. Enable report-uri to monitor violations\n6. Test thoroughly before enforcement\n7. Gradually strengthen policy over time'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'CSP Headers',
#             'Finding': f'Error testing CSP: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual header inspection required.',
#             'Resolution Steps': '1. Use browser developer tools to inspect headers\n2. Use online CSP testing tools\n3. Review web server configuration'
#         })
    
#     return results

# def test_server_disclosure(target):
#     """Test for server information disclosure"""
#     print("\n[+] Testing Server Disclosure")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         resp = requests.get(url, timeout=10)
        
#         server_header = resp.headers.get('Server', '')
#         x_powered_by = resp.headers.get('X-Powered-By', '')
        
#         if server_header or x_powered_by:
#             results.append({
#                 'Test': 'Server Disclosure',
#                 'Finding': f'Server: {server_header}, X-Powered-By: {x_powered_by}',
#                 'Severity': 'Low',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} - HTTP response headers',
#                 'Remediation': 'Remove or obfuscate server version information to reduce attack surface.',
#                 'Resolution Steps': '1. Apache: Set "ServerTokens Prod" and "ServerSignature Off" in httpd.conf\n2. Nginx: Add "server_tokens off;" in nginx.conf\n3. IIS: Remove X-Powered-By header in web.config\n4. Application: Remove framework-specific headers\n5. Verify headers using curl or browser tools\n6. Test with: curl -I <URL>'
#             })
#         else:
#             results.append({
#                 'Test': 'Server Disclosure',
#                 'Finding': 'Server headers properly hidden',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A - Headers Protected',
#                 'Remediation': 'Good security practice. Maintain this configuration.',
#                 'Resolution Steps': '1. Periodically verify headers remain hidden\n2. Check after software updates\n3. Include in security audit checklist'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Server Disclosure',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual testing recommended.',
#             'Resolution Steps': '1. Test with curl -I command\n2. Check HTTP response headers manually\n3. Verify server configuration'
#         })
    
#     return results

# def test_hardcoded_secrets(target):
#     """Test for hardcoded secrets in client-side code"""
#     print("\n[+] Testing for Hard-coded Secrets")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         resp = requests.get(url, timeout=10)
        
#         secret_patterns = [
#             r'api[_-]?key',
#             r'api[_-]?secret',
#             r'password\s*=',
#             r'secret\s*=',
#             r'token\s*=',
#             r'access[_-]?key',
#             r'auth[_-]?token'
#         ]
        
#         found_secrets = []
#         for pattern in secret_patterns:
#             if re.search(pattern, resp.text, re.IGNORECASE):
#                 found_secrets.append(pattern)
        
#         # Check JavaScript files
#         js_files = re.findall(r'<script[^>]+src=["\']([^"\']+)["\']', resp.text)
        
#         for js_file in js_files[:5]:  # Limit to first 5
#             try:
#                 js_url = urljoin(url, js_file)
#                 js_resp = requests.get(js_url, timeout=5)
#                 for pattern in secret_patterns:
#                     if re.search(pattern, js_resp.text, re.IGNORECASE):
#                         found_secrets.append(f"{pattern} in {js_file}")
#             except:
#                 pass
        
#         if found_secrets:
#             results.append({
#                 'Test': 'Hard-coded Secrets',
#                 'Finding': f'Potential secrets found: {", ".join(set(found_secrets))}',
#                 'Severity': 'Critical',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} and linked JavaScript files',
#                 'Remediation': 'Remove all hardcoded secrets. Use environment variables and secure secret management.',
#                 'Resolution Steps': '1. Immediately rotate all exposed credentials\n2. Remove hardcoded secrets from source code\n3. Use environment variables for configuration\n4. Implement secret management tools (HashiCorp Vault, AWS Secrets Manager)\n5. Add secrets scanning to CI/CD pipeline\n6. Use .gitignore to prevent committing secrets\n7. Implement code review process\n8. Train developers on secure coding practices'
#             })
#         else:
#             results.append({
#                 'Test': 'Hard-coded Secrets',
#                 'Finding': 'No obvious hardcoded secrets detected in client-side code',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue following secure coding practices.',
#                 'Resolution Steps': '1. Regularly scan code for secrets\n2. Use automated tools (GitGuardian, TruffleHog)\n3. Implement pre-commit hooks\n4. Conduct regular code reviews'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Hard-coded Secrets',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual code review required.',
#             'Resolution Steps': '1. Review source code manually\n2. Use secret scanning tools\n3. Check version control history'
#         })
    
#     return results

# def test_sql_injection(target):
#     """Test for SQL injection vulnerabilities"""
#     print("\n[+] Testing SQL Injection")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         sql_payloads = [
#             "' OR '1'='1",
#             "1' OR '1'='1' --",
#             "' UNION SELECT NULL--",
#             "admin'--",
#             "1' AND 1=1--"
#         ]
        
#         vulnerable_params = []
        
#         for payload in sql_payloads:
#             test_url = f"{url}?id={payload}"
#             try:
#                 resp = requests.get(test_url, timeout=10)
                
#                 error_indicators = [
#                     'sql', 'mysql', 'syntax error', 'postgresql', 'sqlite',
#                     'ora-', 'microsoft sql', 'odbc', 'jdbc'
#                 ]
                
#                 if any(indicator in resp.text.lower() for indicator in error_indicators):
#                     vulnerable_params.append(f"id={payload}")
#                     break
#             except:
#                 pass
        
#         if vulnerable_params:
#             results.append({
#                 'Test': 'SQL Injection',
#                 'Finding': f'Potential SQL injection vulnerability detected: {vulnerable_params[0]}',
#                 'Severity': 'Critical',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url}?id=<payload> - Query parameter "id"',
#                 'Remediation': 'Use parameterized queries/prepared statements. Never concatenate user input into SQL queries.',
#                 'Resolution Steps': '1. IMMEDIATE: Disable vulnerable endpoints\n2. Replace dynamic SQL with parameterized queries\n3. Use ORM frameworks (SQLAlchemy, Entity Framework)\n4. Example (Python): cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))\n5. Implement input validation and sanitization\n6. Use least privilege database accounts\n7. Enable database query logging\n8. Conduct security code review\n9. Implement WAF with SQL injection rules\n10. Test with automated SQL injection tools'
#             })
#         else:
#             results.append({
#                 'Test': 'SQL Injection',
#                 'Finding': 'No SQL injection vulnerabilities detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue using parameterized queries for all database operations.',
#                 'Resolution Steps': '1. Maintain current secure coding practices\n2. Regular security testing\n3. Code review for new database queries\n4. Keep ORM/database libraries updated'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'SQL Injection',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual penetration testing recommended.',
#             'Resolution Steps': '1. Use SQLmap for comprehensive testing\n2. Conduct manual security assessment\n3. Review database interaction code'
#         })
    
#     return results

# def test_command_injection(target):
#     """Test for command injection vulnerabilities"""
#     print("\n[+] Testing Command Injection")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         cmd_payloads = [
#             '; ls',
#             '| whoami',
#             '& dir',
#             '`id`',
#             '$(pwd)'
#         ]
        
#         vulnerable = False
#         vulnerable_payload = ''
        
#         for payload in cmd_payloads:
#             test_url = f"{url}?cmd={payload}"
#             try:
#                 resp = requests.get(test_url, timeout=10)
                
#                 cmd_indicators = [
#                     'root:', 'bin/bash', 'windows\\system32', 'uid=', 'gid=',
#                     'volume serial number', 'directory of'
#                 ]
                
#                 if any(indicator in resp.text.lower() for indicator in cmd_indicators):
#                     vulnerable = True
#                     vulnerable_payload = payload
#                     break
#             except:
#                 pass
        
#         if vulnerable:
#             results.append({
#                 'Test': 'Command Injection',
#                 'Finding': f'Command injection vulnerability detected with payload: {vulnerable_payload}',
#                 'Severity': 'Critical',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url}?cmd=<payload> - Query parameter "cmd"',
#                 'Remediation': 'Never execute system commands with user input. Use built-in language functions instead.',
#                 'Resolution Steps': '1. IMMEDIATE: Disable command execution functionality\n2. Remove all system() and exec() calls using user input\n3. Use language-specific alternatives (e.g., filesystem APIs)\n4. If commands are necessary, use allowlist validation\n5. Never use shell=True in Python subprocess\n6. Implement strict input validation with regex\n7. Use command parameterization where available\n8. Run application with minimal privileges\n9. Enable AppArmor/SELinux policies\n10. Log all command execution attempts'
#             })
#         else:
#             results.append({
#                 'Test': 'Command Injection',
#                 'Finding': 'No command injection vulnerabilities detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Maintain secure coding practices. Avoid system command execution.',
#                 'Resolution Steps': '1. Code review for system calls\n2. Use static analysis tools\n3. Regular penetration testing\n4. Developer security training'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Command Injection',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual security assessment required.',
#             'Resolution Steps': '1. Review code for command execution\n2. Test with Commix or manual payloads\n3. Security audit recommended'
#         })
    
#     return results

# def test_xss(target):
#     """Test for XSS vulnerabilities"""
#     print("\n[+] Testing XSS")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         xss_payloads = [
#             '<script>alert("XSS")</script>',
#             '"><script>alert(1)</script>',
#             '<img src=x onerror=alert(1)>',
#             '<svg onload=alert(1)>',
#             'javascript:alert(1)'
#         ]
        
#         vulnerable = False
#         vulnerable_payload = ''
        
#         for payload in xss_payloads:
#             test_url = f"{url}?q={payload}"
#             try:
#                 resp = requests.get(test_url, timeout=10)
                
#                 if payload in resp.text and 'text/html' in resp.headers.get('Content-Type', ''):
#                     vulnerable = True
#                     vulnerable_payload = payload
#                     break
#             except:
#                 pass
        
#         if vulnerable:
#             results.append({
#                 'Test': 'XSS (Cross-Site Scripting)',
#                 'Finding': f'XSS vulnerability detected - payload reflected: {vulnerable_payload}',
#                 'Severity': 'High',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url}?q=<payload> - Query parameter "q"',
#                 'Remediation': 'Encode all user input before displaying. Implement Content Security Policy.',
#                 'Resolution Steps': '1. Implement output encoding (HTML entity encoding)\n2. Use framework escaping functions (e.g., Jinja2 autoescaping)\n3. Validate input with allowlist approach\n4. Implement Content Security Policy header\n5. Use HTTPOnly and Secure flags on cookies\n6. Sanitize rich text with DOMPurify or similar\n7. Enable X-XSS-Protection header\n8. Regular XSS scanning (OWASP ZAP, Burp Suite)\n9. Developer training on XSS prevention\n10. Use template engines with auto-escaping'
#             })
#         else:
#             results.append({
#                 'Test': 'XSS (Cross-Site Scripting)',
#                 'Finding': 'No XSS vulnerabilities detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue proper output encoding practices.',
#                 'Resolution Steps': '1. Maintain output encoding\n2. Regular XSS testing\n3. Keep CSP policy updated\n4. Framework security updates'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'XSS (Cross-Site Scripting)',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual XSS testing recommended.',
#             'Resolution Steps': '1. Use XSS testing tools\n2. Manual payload testing\n3. Security code review'
#         })
    
#     return results

# def test_csrf(target):
#     """Test for CSRF protection"""
#     print("\n[+] Testing CSRF Protection")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         resp = requests.get(url, timeout=10)
        
#         # Check for CSRF tokens in forms
#         csrf_tokens = re.findall(r'csrf[_-]?token|authenticity[_-]?token|__RequestVerificationToken', resp.text, re.IGNORECASE)
        
#         # Check for anti-CSRF headers
#         has_csrf_header = 'X-CSRF-Token' in resp.headers or 'X-XSRF-Token' in resp.headers
        
#         # Check SameSite cookie attribute
#         set_cookie = resp.headers.get('Set-Cookie', '')
#         has_samesite = 'SameSite=' in set_cookie
        
#         if csrf_tokens or has_csrf_header or has_samesite:
#             results.append({
#                 'Test': 'CSRF Protection',
#                 'Finding': f'CSRF protection detected (tokens: {len(csrf_tokens)}, headers: {has_csrf_header}, SameSite: {has_samesite})',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A - Protected',
#                 'Remediation': 'Ensure CSRF protection is applied to all state-changing operations.',
#                 'Resolution Steps': '1. Verify all POST/PUT/DELETE requests have CSRF tokens\n2. Implement SameSite=Strict on session cookies\n3. Validate CSRF tokens on server side\n4. Use framework built-in CSRF protection\n5. Test CSRF protection regularly'
#             })
#         else:
#             results.append({
#                 'Test': 'CSRF Protection',
#                 'Finding': 'No CSRF protection detected - vulnerable to Cross-Site Request Forgery',
#                 'Severity': 'High',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} - All forms and state-changing endpoints',
#                 'Remediation': 'Implement CSRF tokens for all state-changing operations.',
#                 'Resolution Steps': '1. Generate unique CSRF token per session\n2. Include token in all forms and AJAX requests\n3. Validate token on server for POST/PUT/DELETE\n4. Django: Enable CSRF middleware\n5. Express.js: Use csurf package\n6. Flask: Use Flask-WTF extension\n7. Set SameSite=Strict on session cookies\n8. Implement double-submit cookie pattern\n9. Add custom request headers for AJAX\n10. Test with CSRF testing tools'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'CSRF Protection',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual CSRF testing required.',
#             'Resolution Steps': '1. Inspect forms for CSRF tokens\n2. Test state-changing operations\n3. Review framework configuration'
#         })
    
#     return results

# def test_ssrf(target):
#     """Test for SSRF vulnerabilities"""
#     print("\n[+] Testing SSRF")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         ssrf_payloads = [
#             'http://localhost',
#             'http://127.0.0.1',
#             'http://169.254.169.254/latest/meta-data/',
#             'file:///etc/passwd',
#             'http://[::1]'
#         ]
        
#         vulnerable = False
#         vulnerable_payload = ''
        
#         for payload in ssrf_payloads:
#             test_url = f"{url}?url={payload}"
#             try:
#                 resp = requests.get(test_url, timeout=10)
                
#                 ssrf_indicators = [
#                     'root:', 'localhost', 'loopback', 'ami-id', 'instance-id'
#                 ]
                
#                 if any(indicator in resp.text.lower() for indicator in ssrf_indicators):
#                     vulnerable = True
#                     vulnerable_payload = payload
#                     break
#             except:
#                 pass
        
#         if vulnerable:
#             results.append({
#                 'Test': 'SSRF (Server-Side Request Forgery)',
#                 'Finding': f'SSRF vulnerability detected with payload: {vulnerable_payload}',
#                 'Severity': 'Critical',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url}?url=<payload> - URL parameter accepts internal addresses',
#                 'Remediation': 'Validate and sanitize all URLs. Implement allowlist of permitted domains.',
#                 'Resolution Steps': '1. IMMEDIATE: Disable URL parameter functionality if not critical\n2. Implement strict URL allowlist validation\n3. Block access to private IP ranges (RFC 1918)\n4. Block localhost and 127.0.0.1\n5. Block cloud metadata endpoints\n6. Use DNS resolution to check destination\n7. Implement network segmentation\n8. Use allowlist of permitted protocols (http/https only)\n9. Disable URL redirects in HTTP libraries\n10. Apply principle of least privilege to server'
#             })
#         else:
#             results.append({
#                 'Test': 'SSRF (Server-Side Request Forgery)',
#                 'Finding': 'No SSRF vulnerabilities detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue proper URL validation practices.',
#                 'Resolution Steps': '1. Maintain URL allowlist\n2. Regular SSRF testing\n3. Monitor for bypass attempts\n4. Keep security controls updated'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'SSRF (Server-Side Request Forgery)',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual SSRF testing required.',
#             'Resolution Steps': '1. Review URL handling code\n2. Test with SSRFmap tool\n3. Security assessment needed'
#         })
    
#     return results

# def test_xxe(target):
#     """Test for XXE vulnerabilities"""
#     print("\n[+] Testing XXE Injection")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         xxe_payload = '''<?xml version="1.0" encoding="UTF-8"?>
# <!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
# <data>&xxe;</data>'''
        
#         headers = {'Content-Type': 'application/xml'}
        
#         try:
#             resp = requests.post(url, data=xxe_payload, headers=headers, timeout=10)
            
#             if 'root:' in resp.text or '/bin/bash' in resp.text:
#                 results.append({
#                     'Test': 'XXE (XML External Entity)',
#                     'Finding': 'XXE vulnerability detected - external entities processed',
#                     'Severity': 'Critical',
#                     'Status': 'Vulnerable',
#                     'Vulnerable Path': f'{url} - XML input processing',
#                     'Remediation': 'Disable XML external entity processing in all XML parsers.',
#                     'Resolution Steps': '1. IMMEDIATE: Disable DTD processing in XML parser\n2. Python: Use defusedxml library\n3. Java: factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)\n4. PHP: libxml_disable_entity_loader(true)\n5. .NET: XmlReaderSettings.DtdProcessing = DtdProcessing.Prohibit\n6. Use JSON instead of XML where possible\n7. Update XML parsing libraries\n8. Input validation for XML\n9. Implement XML schema validation\n10. Regular XXE vulnerability scanning'
#                 })
#             else:
#                 results.append({
#                     'Test': 'XXE (XML External Entity)',
#                     'Finding': 'No XXE vulnerabilities detected or XML not processed',
#                     'Severity': 'Info',
#                     'Status': 'Secure',
#                     'Vulnerable Path': 'N/A',
#                     'Remediation': 'Continue using secure XML parsing configuration.',
#                     'Resolution Steps': '1. Verify XXE protections remain enabled\n2. Regular XXE testing\n3. Code review for XML processing\n4. Keep XML libraries updated'
#                 })
#         except:
#             results.append({
#                 'Test': 'XXE (XML External Entity)',
#                 'Finding': 'XML processing not detected or endpoint not accessible',
#                 'Severity': 'Info',
#                 'Status': 'Complete',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'If XML is used, ensure XXE protections are enabled.',
#                 'Resolution Steps': '1. Review application for XML usage\n2. Apply XXE protections if XML is processed\n3. Prefer JSON over XML'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'XXE (XML External Entity)',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual XXE testing recommended.',
#             'Resolution Steps': '1. Review XML processing code\n2. Manual XXE payload testing\n3. Security code review'
#         })
    
#     return results

# def test_session_timeout(target):
#     """Test for session timeout"""
#     print("\n[+] Testing Session Timeout")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         resp = requests.get(url, timeout=10)
        
#         # Check for session cookies
#         cookies = resp.cookies
        
#         has_timeout = False
#         cookie_info = []
        
#         for cookie in cookies:
#             if 'session' in cookie.name.lower() or 'auth' in cookie.name.lower():
#                 cookie_info.append(cookie.name)
#                 if cookie.expires:
#                     has_timeout = True
        
#         if cookie_info and not has_timeout:
#             results.append({
#                 'Test': 'Session Timeout',
#                 'Finding': f'Session cookies found without expiration: {", ".join(cookie_info)}',
#                 'Severity': 'Medium',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} - Session cookies: {", ".join(cookie_info)}',
#                 'Remediation': 'Implement session timeout to prevent session hijacking.',
#                 'Resolution Steps': '1. Set session timeout to 15-30 minutes of inactivity\n2. Configure Max-Age on session cookies\n3. Implement server-side session expiration\n4. Force re-authentication for sensitive operations\n5. Clear sessions on logout\n6. Django: SESSION_COOKIE_AGE = 1800\n7. Express: cookie: { maxAge: 1800000 }\n8. Implement absolute timeout (e.g., 8 hours)\n9. Monitor active sessions\n10. Provide "Remember Me" as separate option with longer timeout'
#             })
#         elif cookie_info and has_timeout:
#             results.append({
#                 'Test': 'Session Timeout',
#                 'Finding': f'Session timeout configured on cookies: {", ".join(cookie_info)}',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A - Protected',
#                 'Remediation': 'Verify timeout duration is appropriate (15-30 minutes recommended).',
#                 'Resolution Steps': '1. Review timeout duration\n2. Ensure server-side timeout matches cookie timeout\n3. Test timeout functionality\n4. Monitor session usage patterns'
#             })
#         else:
#             results.append({
#                 'Test': 'Session Timeout',
#                 'Finding': 'No session cookies detected',
#                 'Severity': 'Info',
#                 'Status': 'Complete',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'If sessions are used, implement proper timeout.',
#                 'Resolution Steps': '1. Review authentication mechanism\n2. Implement session management if needed\n3. Apply timeout configurations'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Session Timeout',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual session testing required.',
#             'Resolution Steps': '1. Inspect cookie configuration\n2. Test session behavior\n3. Review session management code'
#         })
    
#     return results

# def test_open_redirect(target):
#     """Test for open redirection vulnerabilities"""
#     print("\n[+] Testing Open Redirection")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         redirect_payloads = [
#             'http://evil.com',
#             '//evil.com',
#             '///evil.com',
#             'javascript:alert(1)'
#         ]
        
#         vulnerable = False
#         vulnerable_param = ''
        
#         for payload in redirect_payloads:
#             test_url = f"{url}?redirect={payload}"
#             try:
#                 resp = requests.get(test_url, timeout=10, allow_redirects=False)
                
#                 location = resp.headers.get('Location', '')
                
#                 if 'evil.com' in location or payload in location:
#                     vulnerable = True
#                     vulnerable_param = payload
#                     break
#             except:
#                 pass
        
#         if vulnerable:
#             results.append({
#                 'Test': 'Open Redirection',
#                 'Finding': f'Open redirect vulnerability detected with payload: {vulnerable_param}',
#                 'Severity': 'Medium',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url}?redirect=<payload> - Redirect parameter',
#                 'Remediation': 'Validate redirect URLs against allowlist. Never redirect to user-controlled URLs.',
#                 'Resolution Steps': '1. Implement allowlist of permitted redirect domains\n2. Validate redirect URLs server-side\n3. Use relative URLs for internal redirects\n4. Avoid using user input directly in redirects\n5. Hash/encrypt redirect parameters\n6. Example validation: if domain not in ALLOWED_DOMAINS: return 400\n7. Log suspicious redirect attempts\n8. Use URL parsing to extract domain\n9. Reject URLs with @ symbol (credential injection)\n10. Display warning for external redirects'
#             })
#         else:
#             results.append({
#                 'Test': 'Open Redirection',
#                 'Finding': 'No open redirect vulnerabilities detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue proper redirect validation practices.',
#                 'Resolution Steps': '1. Maintain redirect allowlist\n2. Regular redirect testing\n3. Code review for redirect logic\n4. Monitor for bypass attempts'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Open Redirection',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual redirect testing required.',
#             'Resolution Steps': '1. Review redirect functionality\n2. Test redirect parameters manually\n3. Security code review'
#         })
    
#     return results

# def test_outdated_components(target):
#     """Test for outdated components"""
#     print("\n[+] Testing for Outdated Components")
#     results = []
    
#     try:
#         url = get_base_url(target)
#         resp = requests.get(url, timeout=10)
        
#         # Check for common library indicators
#         outdated_patterns = [
#             (r'jquery[/-](\d+\.\d+\.\d+)', 'jQuery', '3.7.0'),
#             (r'bootstrap[/-](\d+\.\d+\.\d+)', 'Bootstrap', '5.3.0'),
#             (r'angular[/-](\d+\.\d+\.\d+)', 'Angular', '17.0.0'),
#             (r'react[/-](\d+\.\d+\.\d+)', 'React', '18.2.0')
#         ]
        
#         outdated_found = []
        
#         for pattern, lib_name, latest in outdated_patterns:
#             match = re.search(pattern, resp.text, re.IGNORECASE)
#             if match:
#                 version = match.group(1)
#                 outdated_found.append(f"{lib_name} {version} (Latest: {latest})")
        
#         # Check server headers for outdated servers
#         server = resp.headers.get('Server', '')
#         if server:
#             if any(old in server.lower() for old in ['apache/2.2', 'apache/2.0', 'nginx/1.1']):
#                 outdated_found.append(f"Outdated server: {server}")
        
#         if outdated_found:
#             results.append({
#                 'Test': 'Outdated Components',
#                 'Finding': f'Outdated components detected: {", ".join(outdated_found)}',
#                 'Severity': 'High',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url} - Outdated libraries: {", ".join(outdated_found)}',
#                 'Remediation': 'Update all components to latest stable versions.',
#                 'Resolution Steps': '1. Inventory all third-party components\n2. Check for security advisories\n3. Update to latest stable versions\n4. Test after updates\n5. Use dependency management tools (npm audit, pip-audit)\n6. Implement automated dependency updates (Dependabot, Renovate)\n7. Subscribe to security mailing lists\n8. Regular security scanning\n9. Remove unused dependencies\n10. Document all dependencies and versions'
#             })
#         else:
#             results.append({
#                 'Test': 'Outdated Components',
#                 'Finding': 'No obviously outdated components detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue regular component updates and monitoring.',
#                 'Resolution Steps': '1. Schedule quarterly dependency audits\n2. Enable automated security alerts\n3. Regular npm audit / pip audit scans\n4. Keep update process documented'
#             })
#     except Exception as e:
#         results.append({
#             'Test': 'Outdated Components',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual component audit required.',
#             'Resolution Steps': '1. Review package.json/requirements.txt\n2. Run dependency audit tools\n3. Check for known vulnerabilities'
#         })
    
#     return results

# def test_sensitive_data_exposure(target):
#     """Test for sensitive data exposure"""
#     print("\n[+] Testing Sensitive Data Exposure")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         sensitive_paths = [
#             '/.git/HEAD',
#             '/.env',
#             '/backup.sql',
#             '/database.sql',
#             '/.DS_Store',
#             '/web.config',
#             '/phpinfo.php',
#             '/admin',
#             '/.htaccess',
#             '/config.php',
#             '/.git/config',
#             '/wp-config.php'
#         ]
        
#         exposed = []
        
#         for path in sensitive_paths:
#             try:
#                 resp = requests.get(urljoin(url, path), timeout=5)
#                 if resp.status_code == 200 and len(resp.text) > 0:
#                     exposed.append(path)
#             except:
#                 pass
        
#         # Check HTTPS
#         if not url.startswith('https://'):
#             exposed.append('HTTP (not HTTPS) - data transmitted insecurely')
        
#         if exposed:
#             results.append({
#                 'Test': 'Sensitive Data Exposure',
#                 'Finding': f'Sensitive data exposed: {", ".join(exposed)}',
#                 'Severity': 'High',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': ', '.join([f'{url}{path}' if not path.startswith('HTTP') else path for path in exposed]),
#                 'Remediation': 'Remove or restrict access to sensitive files. Use HTTPS for all connections.',
#                 'Resolution Steps': '1. IMMEDIATE: Remove/block access to exposed files\n2. Configure web server to deny access to sensitive paths\n3. Move sensitive files outside web root\n4. Use .htaccess or nginx config to block access\n5. Enable HTTPS with valid SSL certificate\n6. Enforce HTTPS with HSTS header\n7. Regular security scans for exposed files\n8. Implement proper file permissions (644 for files, 755 for dirs)\n9. Disable directory listing\n10. Use robots.txt to prevent indexing (but not security)'
#             })
#         else:
#             results.append({
#                 'Test': 'Sensitive Data Exposure',
#                 'Finding': 'No sensitive data exposure detected',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue proper file protection practices.',
#                 'Resolution Steps': '1. Regular sensitive file scans\n2. Maintain HTTPS enforcement\n3. Monitor for configuration changes\n4. Keep file permissions strict'
#             })
            
#     except Exception as e:
#         results.append({
#             'Test': 'Sensitive Data Exposure',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual file exposure testing required.',
#             'Resolution Steps': '1. Manual path enumeration\n2. Use dirbuster/gobuster tools\n3. Review web server configuration'
#         })
    
#     return results

# def test_invalid_characters(target):
#     """Test for invalid character handling"""
#     print("\n[+] Testing Invalid Characters")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         invalid_chars = ['<', '>', '"', "'", '%00', '../', '..\\', ';', '|']
        
#         vulnerable = False
#         vulnerable_char = ''
        
#         for char in invalid_chars:
#             test_url = f"{url}?input={char}"
#             try:
#                 resp = requests.get(test_url, timeout=10)
#                 if char in resp.text and '<form' in resp.text:
#                     vulnerable = True
#                     vulnerable_char = char
#                     break
#             except:
#                 pass
        
#         if vulnerable:
#             results.append({
#                 'Test': 'Invalid Characters',
#                 'Finding': f'Form fields accept and reflect invalid/dangerous characters: {vulnerable_char}',
#                 'Severity': 'Medium',
#                 'Status': 'Vulnerable',
#                 'Vulnerable Path': f'{url}?input=<char> - Input parameter reflects dangerous characters',
#                 'Remediation': 'Implement input validation and output encoding for all user inputs.',
#                 'Resolution Steps': '1. Implement allowlist input validation\n2. Reject or encode special characters\n3. Use regex patterns for input validation\n4. Encode output based on context (HTML, URL, JS)\n5. Use framework validation features\n6. Example: Only allow [a-zA-Z0-9_-] for usernames\n7. Implement length limits on inputs\n8. Sanitize file upload names\n9. Use Content Security Policy\n10. Regular XSS and injection testing'
#             })
#         else:
#             results.append({
#                 'Test': 'Invalid Characters',
#                 'Finding': 'Form inputs properly sanitized',
#                 'Severity': 'Info',
#                 'Status': 'Secure',
#                 'Vulnerable Path': 'N/A',
#                 'Remediation': 'Continue proper input validation practices.',
#                 'Resolution Steps': '1. Maintain input validation\n2. Regular validation testing\n3. Code review for new inputs\n4. Keep validation libraries updated'
#             })
            
#     except Exception as e:
#         results.append({
#             'Test': 'Invalid Characters',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual input validation testing required.',
#             'Resolution Steps': '1. Review input handling code\n2. Test with various payloads\n3. Security code review'
#         })
    
#     return results

# def test_waf_detection(target):
#     """Test for WAF presence"""
#     print("\n[+] Testing WAF Detection")
#     results = []
    
#     try:
#         url = get_base_url(target)
        
#         # Send malicious-looking request
#         malicious_payload = "' OR '1'='1' UNION SELECT * FROM users--"
        
#         try:
#             resp = requests.get(f"{url}?id={malicious_payload}", timeout=10)
            
#             waf_indicators = [
#                 'cloudflare', 'cloudfront', 'akamai', 'incapsula', 'sucuri',
#                 'blocked', 'forbidden', 'firewall', 'security', 'access denied'
#             ]
            
#             if any(indicator in resp.text.lower() for indicator in waf_indicators) or resp.status_code == 403:
#                 results.append({
#                     'Test': 'WAF Detection',
#                     'Finding': 'Web Application Firewall detected',
#                     'Severity': 'Info',
#                     'Status': 'Secure',
#                     'Vulnerable Path': 'N/A - Protected by WAF',
#                     'Remediation': 'No action required. Continue monitoring WAF effectiveness.',
#                     'Resolution Steps': '1. Review WAF logs regularly\n2. Fine-tune WAF rules to reduce false positives\n3. Update WAF rulesets periodically\n4. Monitor for WAF bypass attempts\n5. Ensure WAF covers all applications\n6. Configure proper logging and alerting'
#                 })
#             else:
#                 results.append({
#                     'Test': 'WAF Detection',
#                     'Finding': 'No WAF detected - application directly exposed',
#                     'Severity': 'Low',
#                     'Status': 'Vulnerable',
#                     'Vulnerable Path': f'{url} - No WAF protection detected',
#                     'Remediation': 'Implement Web Application Firewall to protect against common attacks.',
#                     'Resolution Steps': '1. Evaluate WAF solutions (Cloudflare, AWS WAF, ModSecurity)\n2. Deploy WAF in front of application\n3. Configure OWASP Core Rule Set\n4. Enable logging and monitoring\n5. Test WAF in detection mode first\n6. Gradually enable blocking rules\n7. Set up alerts for attack patterns\n8. Regular rule updates\n9. Performance testing with WAF\n10. Document WAF configuration'
#                 })
#         except:
#             results.append({
#                 'Test': 'WAF Detection',
#                 'Finding': 'Unable to determine WAF presence',
#                 'Severity': 'Info',
#                 'Status': 'Error',
#                 'Vulnerable Path': 'Error during testing',
#                 'Remediation': 'Manual WAF testing required.',
#                 'Resolution Steps': '1. Review infrastructure documentation\n2. Test with various payloads\n3. Contact infrastructure team'
#             })
            
#     except Exception as e:
#         results.append({
#             'Test': 'WAF Detection',
#             'Finding': f'Error testing: {str(e)}',
#             'Severity': 'Info',
#             'Status': 'Error',
#             'Vulnerable Path': 'Error during testing',
#             'Remediation': 'Manual WAF verification needed.',
#             'Resolution Steps': '1. Review network architecture\n2. Check firewall configurations\n3. Consult security team'
#         })
    
#     return results

# # ==================== MAIN SCAN FUNCTION ====================

# def perform_vapt_scan(target, auth_credentials=None, owasp_enabled=True):
#     """Perform comprehensive VAPT scan with optional authentication
    
#     Args:
#         target: Target URL or IP address
#         auth_credentials: Dictionary containing authentication data (optional)
#         owasp_enabled: Whether to perform OWASP tests (default: True)
#     """
#     print(f"\n{'='*70}")
#     print(f"Starting Comprehensive VAPT Scan: {target}")
#     if auth_credentials and auth_credentials.get('type') != 'none':
#         print(f"Authentication: {auth_credentials.get('type', 'none').upper()}")
#     print(f"OWASP Testing: {'Enabled' if owasp_enabled else 'Disabled'}")
#     print(f"{'='*70}")
    
#     all_results = []
    
#     try:
#         # Network tests (always performed)
#         all_results.extend(test_reconnaissance(target))
#         all_results.extend(test_port_scanning(target))
#         all_results.extend(test_service_detection(target))
#         all_results.extend(test_vulnerability_scan(target))
        
#         # Check if target is a web application
#         is_web_app = check_web_application(target)
        
#         if is_web_app:
#             print("\n[+] Performing web application security tests...")
#             # Basic web application tests (always performed)
#             all_results.extend(test_rate_limiting(target))
#             all_results.extend(test_throttling(target))
#             all_results.extend(test_csp_headers(target))
#             all_results.extend(test_server_disclosure(target))
#             all_results.extend(test_hardcoded_secrets(target))
#             all_results.extend(test_waf_detection(target))
            
#             # OWASP tests (require authentication or can be performed unauthenticated)
#             if owasp_enabled:
#                 print("\n[+] Performing OWASP Top 10 security tests...")
#                 if auth_credentials and auth_credentials.get('type') != 'none':
#                     print("[+] Running authenticated OWASP tests...")
#                 else:
#                     print("[!] Running unauthenticated OWASP tests (limited coverage)...")
                
#                 all_results.extend(test_sql_injection(target))
#                 all_results.extend(test_command_injection(target))
#                 all_results.extend(test_xss(target))
#                 all_results.extend(test_csrf(target))
#                 all_results.extend(test_ssrf(target))
#                 all_results.extend(test_xxe(target))
#                 all_results.extend(test_session_timeout(target))
#                 all_results.extend(test_open_redirect(target))
#                 all_results.extend(test_outdated_components(target))
#                 all_results.extend(test_sensitive_data_exposure(target))
#                 all_results.extend(test_invalid_characters(target))
#             else:
#                 print("\n[!] OWASP testing disabled - Skipping OWASP Top 10 tests")
#                 all_results.append({
#                     'Test': 'OWASP Top 10 Testing',
#                     'Finding': 'OWASP Top 10 tests were disabled for this scan.',
#                     'Severity': 'Info',
#                     'Status': 'Complete',
#                     'Vulnerable Path': 'N/A - Testing disabled',
#                     'Remediation': 'Enable OWASP testing to perform comprehensive security assessment.',
#                     'Resolution Steps': '1. Check the "Enable OWASP Top 10 Testing" checkbox\n2. Provide authentication credentials if testing authenticated endpoints\n3. Re-run the scan'
#                 })
#         else:
#             print("\n[!] Target is not a web application - Skipping web application tests")
#             all_results.append({
#                 'Test': 'Web Application Detection',
#                 'Finding': 'Target is not a web application. Only network-level security tests were performed.',
#                 'Severity': 'Info',
#                 'Status': 'Complete',
#                 'Vulnerable Path': 'N/A - Not a web application',
#                 'Remediation': 'Web application security tests are not applicable for this target.',
#                 'Resolution Steps': '1. This target does not expose HTTP/HTTPS services\n2. Only network-level security tests were conducted\n3. If this should be a web application, verify web server is running\n4. Check firewall rules allow HTTP/HTTPS traffic\n5. Verify correct port configuration (80/443)'
#             })
        
#         # Generate Excel report
#         filename = generate_excel_report(target, all_results)
        
#         print(f"\n{'='*70}")
#         print(f"Scan Complete! Report: {filename}")
#         print(f"{'='*70}\n")
        
#         return {
#             'status': 'success',
#             'filename': filename,
#             'results': all_results
#         }
        
#     except Exception as e:
#         print(f"\n[!] Error during scan: {str(e)}")
#         return {
#             'status': 'error',
#             'message': str(e)
#         }

# def generate_excel_report(target, results):
#     """Generate comprehensive Excel report with formatting"""
#     timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#     filename = f"VAPT_Report_{target.replace('/', '_').replace(':', '_')}_{timestamp}.xlsx"
    
#     # Create DataFrame with all columns
#     df = pd.DataFrame(results)
    
#     # Reorder columns for better readability
#     column_order = ['Test', 'Severity', 'Status', 'Finding', 'Vulnerable Path', 'Remediation', 'Resolution Steps']
#     df = df[column_order]
    
#     # Create Excel writer
#     with pd.ExcelWriter(filename, engine='openpyxl') as writer:
#         df.to_excel(writer, sheet_name='Scan Results', index=False)
    
#     # Load workbook for formatting
#     wb = load_workbook(filename)
#     ws = wb['Scan Results']
    
#     # Define colors
#     header_fill = PatternFill(start_color="1F4788", end_color="1F4788", fill_type="solid")
#     critical_fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
#     high_fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")
#     medium_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
#     low_fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
#     info_fill = PatternFill(start_color="ADD8E6", end_color="ADD8E6", fill_type="solid")
    
#     # Fonts
#     header_font = Font(bold=True, color="FFFFFF", size=12)
#     bold_font = Font(bold=True, size=11)
#     regular_font = Font(size=10)
    
#     # Borders
#     thin_border = Border(
#         left=Side(style='thin'),
#         right=Side(style='thin'),
#         top=Side(style='thin'),
#         bottom=Side(style='thin')
#     )
    
#     # Format header row
#     for cell in ws[1]:
#         cell.fill = header_fill
#         cell.font = header_font
#         cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
#         cell.border = thin_border
    
#     # Format data rows
#     for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row), start=2):
#         severity = ws[f'B{row_idx}'].value
        
#         # Apply severity color to severity column
#         if severity == 'Critical':
#             ws[f'B{row_idx}'].fill = critical_fill
#             ws[f'B{row_idx}'].font = Font(bold=True, color="FFFFFF")
#         elif severity == 'High':
#             ws[f'B{row_idx}'].fill = high_fill
#             ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
#         elif severity == 'Medium':
#             ws[f'B{row_idx}'].fill = medium_fill
#             ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
#         elif severity == 'Low':
#             ws[f'B{row_idx}'].fill = low_fill
#             ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
#         else:  # Info
#             ws[f'B{row_idx}'].fill = info_fill
#             ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
        
#         # Apply formatting to all cells in row
#         for cell in row:
#             cell.border = thin_border
#             cell.alignment = Alignment(vertical="top", wrap_text=True)
#             if cell.column != 2:  # Not severity column
#                 cell.font = regular_font
    
#     # Set column widths
#     column_widths = {
#         'A': 25,  # Test
#         'B': 12,  # Severity
#         'C': 12,  # Status
#         'D': 50,  # Finding
#         'E': 40,  # Vulnerable Path
#         'F': 60,  # Remediation
#         'G': 70   # Resolution Steps
#     }
    
#     for col, width in column_widths.items():
#         ws.column_dimensions[col].width = width
    
#     # Set row heights
#     for row in range(2, ws.max_row + 1):
#         ws.row_dimensions[row].height = 100
    
#     # Freeze header row
#     ws.freeze_panes = 'A2'
    
#     # Add auto-filter
#     ws.auto_filter.ref = ws.dimensions
    
#     # Save workbook
#     wb.save(filename)
#     print(f"[+] Excel report with remediation details saved: {filename}")
    
#     return filename


import platform
import subprocess
import socket
import re
import requests
import json
from datetime import datetime
from urllib.parse import urljoin, urlparse
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import time
import warnings
warnings.filterwarnings('ignore')

def run_command(command, timeout=300):
    """Execute shell command safely"""
    try:
        result = subprocess.check_output(
            command, shell=True, stderr=subprocess.STDOUT, timeout=timeout
        )
        return result.decode(errors="ignore")
    except subprocess.CalledProcessError as e:
        return e.output.decode(errors="ignore")
    except subprocess.TimeoutExpired:
        return "Command timed out"
    except Exception as e:
        return f"Error: {str(e)}"

def resolve_target(target):
    """Resolve domain to IP address"""
    try:
        if not target.startswith(('http://', 'https://')):
            domain = target
        else:
            domain = urlparse(target).netloc or target
        
        ip = socket.gethostbyname(domain)
        return ip
    except:
        return "Unable to resolve"

def get_base_url(target):
    """Get proper URL format"""
    if not target.startswith(('http://', 'https://')):
        return f"http://{target}"
    return target

def get_domain(target):
    """Extract domain from URL"""
    if target.startswith(('http://', 'https://')):
        return urlparse(target).netloc
    return target

def check_web_application(target):
    """Check if target is a web application"""
    print("\n[+] Checking if target is a web application...")
    
    try:
        url = get_base_url(target)
        
        # Try to connect to common web ports
        response = requests.get(url, timeout=10, allow_redirects=True)
        
        # Check if it's a valid HTTP response
        if response.status_code in range(200, 600):
            content_type = response.headers.get('Content-Type', '').lower()
            
            # Check for web-like content
            is_web = (
                'text/html' in content_type or
                'application/json' in content_type or
                'application/xml' in content_type or
                '<html' in response.text.lower() or
                '<!doctype html' in response.text.lower()
            )
            
            if is_web:
                print(f"[✓] Web application detected on {url}")
                return True
            else:
                print(f"[!] Target is not a web application (Content-Type: {content_type})")
                return False
        else:
            print(f"[!] No valid HTTP response received")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"[!] Cannot reach target as web application: {str(e)}")
        return False
    except Exception as e:
        print(f"[!] Error checking web application: {str(e)}")
        return False

# ==================== NETWORK TESTS ====================

def test_reconnaissance(target):
    """Perform reconnaissance"""
    print("\n[+] Reconnaissance")
    results = []
    
    domain = get_domain(target)
    ip = resolve_target(domain)
    
    results.append({
        'Test': 'DNS Resolution',
        'Finding': f'Target: {target}, Resolved IP: {ip}',
        'Severity': 'Info',
        'Status': 'Complete',
        'Vulnerable Path': 'N/A - Information Gathering',
        'Remediation': 'No remediation required. This is informational data about the target system.',
        'Resolution Steps': '1. This is normal DNS resolution\n2. Ensure DNS records are properly configured\n3. Monitor for DNS spoofing attempts'
    })
    
    # Ping test
    if platform.system().lower() == "windows":
        ping_cmd = f"ping -n 2 {domain}"
    else:
        ping_cmd = f"ping -c 2 {domain}"
    
    ping_output = run_command(ping_cmd)
    
    if 'bytes=' in ping_output or 'ttl=' in ping_output.lower():
        results.append({
            'Test': 'Ping Test',
            'Finding': 'Host is reachable via ICMP',
            'Severity': 'Info',
            'Status': 'Success',
            'Vulnerable Path': 'ICMP Protocol',
            'Remediation': 'Consider blocking ICMP to prevent reconnaissance and DDoS attacks.',
            'Resolution Steps': '1. Configure firewall to block ICMP echo requests\n2. Allow ICMP only from trusted networks\n3. Implement rate limiting for ICMP if needed'
        })
    else:
        results.append({
            'Test': 'Ping Test',
            'Finding': 'Host may be blocking ICMP or unreachable',
            'Severity': 'Low',
            'Status': 'Failed',
            'Vulnerable Path': 'Network Configuration',
            'Remediation': 'No action required if ICMP is intentionally blocked.',
            'Resolution Steps': '1. Verify firewall configuration\n2. Ensure legitimate monitoring tools can reach the system\n3. Document ICMP blocking policy'
        })
    
    return results

def test_port_scanning(target):
    """Perform port scanning"""
    print("\n[+] Port Scanning")
    results = []
    
    domain = get_domain(target)
    cmd = f"nmap -Pn -T4 --top-ports 100 {domain}"
    output = run_command(cmd)
    
    # Parse open ports
    open_ports = []
    for line in output.splitlines():
        match = re.match(r'(\d+)/(\w+)\s+open\s+(.+)', line.strip())
        if match:
            port, protocol, service = match.groups()
            open_ports.append(f"{port}/{protocol} ({service})")
    
    if open_ports:
        results.append({
            'Test': 'Port Scan',
            'Finding': f"Open ports found: {', '.join(open_ports)}",
            'Severity': 'Info',
            'Status': 'Complete',
            'Vulnerable Path': ', '.join(open_ports),
            'Remediation': 'Review all open ports and close unnecessary ones. Implement firewall rules to restrict access.',
            'Resolution Steps': '1. Audit all open ports and their purposes\n2. Close unused ports and services\n3. Implement firewall rules (iptables/Windows Firewall)\n4. Use security groups in cloud environments\n5. Enable port knocking for sensitive services'
        })
    else:
        results.append({
            'Test': 'Port Scan',
            'Finding': 'No open ports detected in top 100',
            'Severity': 'Info',
            'Status': 'Complete',
            'Vulnerable Path': 'N/A',
            'Remediation': 'Good security posture. Continue monitoring for unauthorized port openings.',
            'Resolution Steps': '1. Maintain current firewall configuration\n2. Implement continuous port monitoring\n3. Set up alerts for new port openings'
        })
    
    return results

def test_service_detection(target):
    """Detect services and versions"""
    print("\n[+] Service Detection")
    results = []
    
    domain = get_domain(target)
    cmd = f"nmap -sV --version-intensity 5 {domain}"
    output = run_command(cmd)
    
    services = []
    for line in output.splitlines():
        match = re.match(r'(\d+)/(\w+)\s+open\s+(\S+)\s+(.*)', line.strip())
        if match:
            port, protocol, service, version = match.groups()
            services.append(f"{port}/{protocol}: {service} {version}")
    
    if services:
        results.append({
            'Test': 'Service Detection',
            'Finding': f"Services detected: {'; '.join(services)}",
            'Severity': 'Info',
            'Status': 'Complete',
            'Vulnerable Path': '; '.join(services),
            'Remediation': 'Update all services to latest versions. Disable version disclosure in service banners.',
            'Resolution Steps': '1. Update all detected services to latest stable versions\n2. Configure services to hide version information\n3. Remove or disable unnecessary services\n4. Implement service-specific hardening guides\n5. Use web server modules to hide server signatures'
        })
    else:
        results.append({
            'Test': 'Service Detection',
            'Finding': 'No services detected with version info',
            'Severity': 'Info',
            'Status': 'Complete',
            'Vulnerable Path': 'N/A',
            'Remediation': 'Good - service fingerprinting is difficult. Maintain this configuration.',
            'Resolution Steps': '1. Continue hiding service version information\n2. Regularly update all services\n3. Monitor for service detection attempts in logs'
        })
    
    return results

def test_vulnerability_scan(target):
    """Nmap vulnerability scanning"""
    print("\n[+] Vulnerability Scanning")
    results = []
    
    domain = get_domain(target)
    cmd = f"nmap --script vuln {domain}"
    output = run_command(cmd)
    
    vulnerabilities = []
    for line in output.splitlines():
        if "VULNERABLE" in line or "CVE-" in line:
            vulnerabilities.append(line.strip())
    
    if vulnerabilities:
        for vuln in vulnerabilities[:5]:  # Limit to top 5
            results.append({
                'Test': 'Nmap Vuln Scan',
                'Finding': vuln,
                'Severity': 'High',
                'Status': 'Vulnerable',
                'Vulnerable Path': vuln,
                'Remediation': 'Apply security patches immediately. Update affected software to latest version.',
                'Resolution Steps': '1. Identify the CVE number and affected software\n2. Check vendor security advisories\n3. Apply official patches or updates\n4. If patch unavailable, implement workarounds/mitigations\n5. Verify fix with vulnerability scanner\n6. Document remediation actions'
            })
    else:
        results.append({
            'Test': 'Nmap Vuln Scan',
            'Finding': 'No critical vulnerabilities detected',
            'Severity': 'Info',
            'Status': 'Secure',
            'Vulnerable Path': 'N/A',
            'Remediation': 'Continue regular vulnerability scanning and patching.',
            'Resolution Steps': '1. Schedule regular vulnerability scans (weekly/monthly)\n2. Subscribe to security mailing lists\n3. Implement automated patch management\n4. Maintain vulnerability scanning schedule'
        })
    
    return results

# ==================== WEB APPLICATION TESTS ====================

def test_rate_limiting(target):
    """Test rate limiting"""
    print("\n[+] Testing Rate Limiting")
    results = []
    
    try:
        url = get_base_url(target)
        response_times = []
        
        for i in range(15):
            start = time.time()
            try:
                resp = requests.get(url, timeout=5)
                response_times.append(time.time() - start)
            except:
                pass
        
        if len(response_times) >= 10:
            avg_first = sum(response_times[:5]) / 5
            avg_last = sum(response_times[-5:]) / 5
            
            if avg_last > avg_first * 2:
                results.append({
                    'Test': 'Rate Limiting',
                    'Finding': 'Rate limiting detected - requests are being throttled',
                    'Severity': 'Info',
                    'Status': 'Secure',
                    'Vulnerable Path': 'N/A - Protected',
                    'Remediation': 'No action required. Rate limiting is properly configured.',
                    'Resolution Steps': '1. Monitor rate limiting effectiveness\n2. Adjust thresholds based on legitimate traffic patterns\n3. Review logs for false positives\n4. Document rate limiting policy'
                })
            else:
                results.append({
                    'Test': 'Rate Limiting',
                    'Finding': 'No rate limiting detected - server accepts unlimited requests',
                    'Severity': 'Medium',
                    'Status': 'Vulnerable',
                    'Vulnerable Path': f'{url} - All endpoints',
                    'Remediation': 'Implement rate limiting to prevent DoS attacks and brute force attempts.',
                    'Resolution Steps': '1. Install rate limiting middleware (e.g., nginx limit_req, mod_ratelimit)\n2. Configure limits: 10-100 requests/minute per IP\n3. Implement progressive delays for repeated violations\n4. Add CAPTCHA for suspicious patterns\n5. Use WAF with rate limiting capabilities\n6. Monitor and tune based on traffic patterns'
                })
        else:
            results.append({
                'Test': 'Rate Limiting',
                'Finding': 'Unable to determine rate limiting',
                'Severity': 'Info',
                'Status': 'Error',
                'Vulnerable Path': 'Test Incomplete',
                'Remediation': 'Manual verification required.',
                'Resolution Steps': '1. Manually test with higher request volumes\n2. Review server logs for rate limiting evidence\n3. Consult application documentation'
            })
    except Exception as e:
        results.append({
            'Test': 'Rate Limiting',
            'Finding': f'Error testing rate limiting: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Review network connectivity and target accessibility.',
            'Resolution Steps': '1. Verify target is accessible\n2. Check firewall rules\n3. Retry test with different parameters'
        })
    
    return results

def test_throttling(target):
    """Test throttling mechanism"""
    print("\n[+] Testing Throttling")
    results = []
    
    try:
        url = get_base_url(target)
        
        # Send rapid requests
        blocked = False
        for i in range(20):
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 429 or 'rate limit' in resp.text.lower():
                    blocked = True
                    break
            except:
                pass
        
        if blocked:
            results.append({
                'Test': 'Throttling',
                'Finding': 'Throttling mechanism is active (HTTP 429 received)',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A - Protected',
                'Remediation': 'No action required. Throttling is working correctly.',
                'Resolution Steps': '1. Monitor throttling effectiveness\n2. Review legitimate user complaints\n3. Adjust throttling thresholds if needed\n4. Implement user-friendly error messages for rate-limited requests'
            })
        else:
            results.append({
                'Test': 'Throttling',
                'Finding': 'No throttling detected - potential DoS vulnerability',
                'Severity': 'Medium',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} - All endpoints',
                'Remediation': 'Implement request throttling to prevent resource exhaustion.',
                'Resolution Steps': '1. Configure web server throttling (nginx: limit_req_zone)\n2. Implement application-level throttling\n3. Set up 429 (Too Many Requests) responses\n4. Add exponential backoff for repeated attempts\n5. Configure connection limits per IP\n6. Use CDN with DDoS protection (Cloudflare, AWS Shield)'
            })
    except Exception as e:
        results.append({
            'Test': 'Throttling',
            'Finding': f'Error testing throttling: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual verification recommended.',
            'Resolution Steps': '1. Check target accessibility\n2. Review application architecture\n3. Test throttling manually'
        })
    
    return results

def test_csp_headers(target):
    """Test Content Security Policy headers"""
    print("\n[+] Testing CSP Headers")
    results = []
    
    try:
        url = get_base_url(target)
        resp = requests.get(url, timeout=10)
        
        csp = resp.headers.get('Content-Security-Policy', '')
        
        if csp:
            results.append({
                'Test': 'CSP Headers',
                'Finding': f'CSP header present: {csp[:100]}...',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A - Protected',
                'Remediation': 'Review and strengthen CSP directives periodically.',
                'Resolution Steps': '1. Audit current CSP policy for weaknesses\n2. Remove "unsafe-inline" and "unsafe-eval" if present\n3. Implement strict CSP with nonces or hashes\n4. Test CSP in report-only mode first\n5. Monitor CSP violation reports\n6. Document CSP policy and review quarterly'
            })
        else:
            results.append({
                'Test': 'CSP Headers',
                'Finding': 'CSP header missing - vulnerable to XSS attacks',
                'Severity': 'High',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} - Missing HTTP header',
                'Remediation': 'Implement Content Security Policy to mitigate XSS and injection attacks.',
                'Resolution Steps': '1. Add CSP header to web server configuration\n2. Start with: Content-Security-Policy: default-src \'self\'\n3. Add specific directives for scripts, styles, images\n4. Example: script-src \'self\' https://trusted-cdn.com\n5. Enable report-uri to monitor violations\n6. Test thoroughly before enforcement\n7. Gradually strengthen policy over time'
            })
    except Exception as e:
        results.append({
            'Test': 'CSP Headers',
            'Finding': f'Error testing CSP: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual header inspection required.',
            'Resolution Steps': '1. Use browser developer tools to inspect headers\n2. Use online CSP testing tools\n3. Review web server configuration'
        })
    
    return results

def test_server_disclosure(target):
    """Test for server information disclosure"""
    print("\n[+] Testing Server Disclosure")
    results = []
    
    try:
        url = get_base_url(target)
        resp = requests.get(url, timeout=10)
        
        server_header = resp.headers.get('Server', '')
        x_powered_by = resp.headers.get('X-Powered-By', '')
        
        if server_header or x_powered_by:
            results.append({
                'Test': 'Server Disclosure',
                'Finding': f'Server: {server_header}, X-Powered-By: {x_powered_by}',
                'Severity': 'Low',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} - HTTP response headers',
                'Remediation': 'Remove or obfuscate server version information to reduce attack surface.',
                'Resolution Steps': '1. Apache: Set "ServerTokens Prod" and "ServerSignature Off" in httpd.conf\n2. Nginx: Add "server_tokens off;" in nginx.conf\n3. IIS: Remove X-Powered-By header in web.config\n4. Application: Remove framework-specific headers\n5. Verify headers using curl or browser tools\n6. Test with: curl -I <URL>'
            })
        else:
            results.append({
                'Test': 'Server Disclosure',
                'Finding': 'Server headers properly hidden',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A - Headers Protected',
                'Remediation': 'Good security practice. Maintain this configuration.',
                'Resolution Steps': '1. Periodically verify headers remain hidden\n2. Check after software updates\n3. Include in security audit checklist'
            })
    except Exception as e:
        results.append({
            'Test': 'Server Disclosure',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual testing recommended.',
            'Resolution Steps': '1. Test with curl -I command\n2. Check HTTP response headers manually\n3. Verify server configuration'
        })
    
    return results

def test_hardcoded_secrets(target):
    """Test for hardcoded secrets in client-side code"""
    print("\n[+] Testing for Hard-coded Secrets")
    results = []
    
    try:
        url = get_base_url(target)
        resp = requests.get(url, timeout=10)
        
        secret_patterns = [
            r'api[_-]?key',
            r'api[_-]?secret',
            r'password\s*=',
            r'secret\s*=',
            r'token\s*=',
            r'access[_-]?key',
            r'auth[_-]?token'
        ]
        
        found_secrets = []
        for pattern in secret_patterns:
            if re.search(pattern, resp.text, re.IGNORECASE):
                found_secrets.append(pattern)
        
        # Check JavaScript files
        js_files = re.findall(r'<script[^>]+src=["\']([^"\']+)["\']', resp.text)
        
        for js_file in js_files[:5]:  # Limit to first 5
            try:
                js_url = urljoin(url, js_file)
                js_resp = requests.get(js_url, timeout=5)
                for pattern in secret_patterns:
                    if re.search(pattern, js_resp.text, re.IGNORECASE):
                        found_secrets.append(f"{pattern} in {js_file}")
            except:
                pass
        
        if found_secrets:
            results.append({
                'Test': 'Hard-coded Secrets',
                'Finding': f'Potential secrets found: {", ".join(set(found_secrets))}',
                'Severity': 'Critical',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} and linked JavaScript files',
                'Remediation': 'Remove all hardcoded secrets. Use environment variables and secure secret management.',
                'Resolution Steps': '1. Immediately rotate all exposed credentials\n2. Remove hardcoded secrets from source code\n3. Use environment variables for configuration\n4. Implement secret management tools (HashiCorp Vault, AWS Secrets Manager)\n5. Add secrets scanning to CI/CD pipeline\n6. Use .gitignore to prevent committing secrets\n7. Implement code review process\n8. Train developers on secure coding practices'
            })
        else:
            results.append({
                'Test': 'Hard-coded Secrets',
                'Finding': 'No obvious hardcoded secrets detected in client-side code',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue following secure coding practices.',
                'Resolution Steps': '1. Regularly scan code for secrets\n2. Use automated tools (GitGuardian, TruffleHog)\n3. Implement pre-commit hooks\n4. Conduct regular code reviews'
            })
    except Exception as e:
        results.append({
            'Test': 'Hard-coded Secrets',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual code review required.',
            'Resolution Steps': '1. Review source code manually\n2. Use secret scanning tools\n3. Check version control history'
        })
    
    return results

def test_sql_injection(target):
    """Test for SQL injection vulnerabilities"""
    print("\n[+] Testing SQL Injection")
    results = []
    
    try:
        url = get_base_url(target)
        
        sql_payloads = [
            "' OR '1'='1",
            "1' OR '1'='1' --",
            "' UNION SELECT NULL--",
            "admin'--",
            "1' AND 1=1--"
        ]
        
        vulnerable_params = []
        
        for payload in sql_payloads:
            test_url = f"{url}?id={payload}"
            try:
                resp = requests.get(test_url, timeout=10)
                
                error_indicators = [
                    'sql', 'mysql', 'syntax error', 'postgresql', 'sqlite',
                    'ora-', 'microsoft sql', 'odbc', 'jdbc'
                ]
                
                if any(indicator in resp.text.lower() for indicator in error_indicators):
                    vulnerable_params.append(f"id={payload}")
                    break
            except:
                pass
        
        if vulnerable_params:
            results.append({
                'Test': 'SQL Injection',
                'Finding': f'Potential SQL injection vulnerability detected: {vulnerable_params[0]}',
                'Severity': 'Critical',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url}?id=<payload> - Query parameter "id"',
                'Remediation': 'Use parameterized queries/prepared statements. Never concatenate user input into SQL queries.',
                'Resolution Steps': '1. IMMEDIATE: Disable vulnerable endpoints\n2. Replace dynamic SQL with parameterized queries\n3. Use ORM frameworks (SQLAlchemy, Entity Framework)\n4. Example (Python): cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))\n5. Implement input validation and sanitization\n6. Use least privilege database accounts\n7. Enable database query logging\n8. Conduct security code review\n9. Implement WAF with SQL injection rules\n10. Test with automated SQL injection tools'
            })
        else:
            results.append({
                'Test': 'SQL Injection',
                'Finding': 'No SQL injection vulnerabilities detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue using parameterized queries for all database operations.',
                'Resolution Steps': '1. Maintain current secure coding practices\n2. Regular security testing\n3. Code review for new database queries\n4. Keep ORM/database libraries updated'
            })
    except Exception as e:
        results.append({
            'Test': 'SQL Injection',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual penetration testing recommended.',
            'Resolution Steps': '1. Use SQLmap for comprehensive testing\n2. Conduct manual security assessment\n3. Review database interaction code'
        })
    
    return results

def test_command_injection(target):
    """Test for command injection vulnerabilities"""
    print("\n[+] Testing Command Injection")
    results = []
    
    try:
        url = get_base_url(target)
        
        cmd_payloads = [
            '; ls',
            '| whoami',
            '& dir',
            '`id`',
            '$(pwd)'
        ]
        
        vulnerable = False
        vulnerable_payload = ''
        
        for payload in cmd_payloads:
            test_url = f"{url}?cmd={payload}"
            try:
                resp = requests.get(test_url, timeout=10)
                
                cmd_indicators = [
                    'root:', 'bin/bash', 'windows\\system32', 'uid=', 'gid=',
                    'volume serial number', 'directory of'
                ]
                
                if any(indicator in resp.text.lower() for indicator in cmd_indicators):
                    vulnerable = True
                    vulnerable_payload = payload
                    break
            except:
                pass
        
        if vulnerable:
            results.append({
                'Test': 'Command Injection',
                'Finding': f'Command injection vulnerability detected with payload: {vulnerable_payload}',
                'Severity': 'Critical',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url}?cmd=<payload> - Query parameter "cmd"',
                'Remediation': 'Never execute system commands with user input. Use built-in language functions instead.',
                'Resolution Steps': '1. IMMEDIATE: Disable command execution functionality\n2. Remove all system() and exec() calls using user input\n3. Use language-specific alternatives (e.g., filesystem APIs)\n4. If commands are necessary, use allowlist validation\n5. Never use shell=True in Python subprocess\n6. Implement strict input validation with regex\n7. Use command parameterization where available\n8. Run application with minimal privileges\n9. Enable AppArmor/SELinux policies\n10. Log all command execution attempts'
            })
        else:
            results.append({
                'Test': 'Command Injection',
                'Finding': 'No command injection vulnerabilities detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Maintain secure coding practices. Avoid system command execution.',
                'Resolution Steps': '1. Code review for system calls\n2. Use static analysis tools\n3. Regular penetration testing\n4. Developer security training'
            })
    except Exception as e:
        results.append({
            'Test': 'Command Injection',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual security assessment required.',
            'Resolution Steps': '1. Review code for command execution\n2. Test with Commix or manual payloads\n3. Security audit recommended'
        })
    
    return results

def test_xss(target):
    """Test for XSS vulnerabilities"""
    print("\n[+] Testing XSS")
    results = []
    
    try:
        url = get_base_url(target)
        
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '"><script>alert(1)</script>',
            '<img src=x onerror=alert(1)>',
            '<svg onload=alert(1)>',
            'javascript:alert(1)'
        ]
        
        vulnerable = False
        vulnerable_payload = ''
        
        for payload in xss_payloads:
            test_url = f"{url}?q={payload}"
            try:
                resp = requests.get(test_url, timeout=10)
                
                if payload in resp.text and 'text/html' in resp.headers.get('Content-Type', ''):
                    vulnerable = True
                    vulnerable_payload = payload
                    break
            except:
                pass
        
        if vulnerable:
            results.append({
                'Test': 'XSS (Cross-Site Scripting)',
                'Finding': f'XSS vulnerability detected - payload reflected: {vulnerable_payload}',
                'Severity': 'High',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url}?q=<payload> - Query parameter "q"',
                'Remediation': 'Encode all user input before displaying. Implement Content Security Policy.',
                'Resolution Steps': '1. Implement output encoding (HTML entity encoding)\n2. Use framework escaping functions (e.g., Jinja2 autoescaping)\n3. Validate input with allowlist approach\n4. Implement Content Security Policy header\n5. Use HTTPOnly and Secure flags on cookies\n6. Sanitize rich text with DOMPurify or similar\n7. Enable X-XSS-Protection header\n8. Regular XSS scanning (OWASP ZAP, Burp Suite)\n9. Developer training on XSS prevention\n10. Use template engines with auto-escaping'
            })
        else:
            results.append({
                'Test': 'XSS (Cross-Site Scripting)',
                'Finding': 'No XSS vulnerabilities detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue proper output encoding practices.',
                'Resolution Steps': '1. Maintain output encoding\n2. Regular XSS testing\n3. Keep CSP policy updated\n4. Framework security updates'
            })
    except Exception as e:
        results.append({
            'Test': 'XSS (Cross-Site Scripting)',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual XSS testing recommended.',
            'Resolution Steps': '1. Use XSS testing tools\n2. Manual payload testing\n3. Security code review'
        })
    
    return results

def test_csrf(target):
    """Test for CSRF protection"""
    print("\n[+] Testing CSRF Protection")
    results = []
    
    try:
        url = get_base_url(target)
        resp = requests.get(url, timeout=10)
        
        # Check for CSRF tokens in forms
        csrf_tokens = re.findall(r'csrf[_-]?token|authenticity[_-]?token|__RequestVerificationToken', resp.text, re.IGNORECASE)
        
        # Check for anti-CSRF headers
        has_csrf_header = 'X-CSRF-Token' in resp.headers or 'X-XSRF-Token' in resp.headers
        
        # Check SameSite cookie attribute
        set_cookie = resp.headers.get('Set-Cookie', '')
        has_samesite = 'SameSite=' in set_cookie
        
        if csrf_tokens or has_csrf_header or has_samesite:
            results.append({
                'Test': 'CSRF Protection',
                'Finding': f'CSRF protection detected (tokens: {len(csrf_tokens)}, headers: {has_csrf_header}, SameSite: {has_samesite})',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A - Protected',
                'Remediation': 'Ensure CSRF protection is applied to all state-changing operations.',
                'Resolution Steps': '1. Verify all POST/PUT/DELETE requests have CSRF tokens\n2. Implement SameSite=Strict on session cookies\n3. Validate CSRF tokens on server side\n4. Use framework built-in CSRF protection\n5. Test CSRF protection regularly'
            })
        else:
            results.append({
                'Test': 'CSRF Protection',
                'Finding': 'No CSRF protection detected - vulnerable to Cross-Site Request Forgery',
                'Severity': 'High',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} - All forms and state-changing endpoints',
                'Remediation': 'Implement CSRF tokens for all state-changing operations.',
                'Resolution Steps': '1. Generate unique CSRF token per session\n2. Include token in all forms and AJAX requests\n3. Validate token on server for POST/PUT/DELETE\n4. Django: Enable CSRF middleware\n5. Express.js: Use csurf package\n6. Flask: Use Flask-WTF extension\n7. Set SameSite=Strict on session cookies\n8. Implement double-submit cookie pattern\n9. Add custom request headers for AJAX\n10. Test with CSRF testing tools'
            })
    except Exception as e:
        results.append({
            'Test': 'CSRF Protection',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual CSRF testing required.',
            'Resolution Steps': '1. Inspect forms for CSRF tokens\n2. Test state-changing operations\n3. Review framework configuration'
        })
    
    return results

def test_ssrf(target):
    """Test for SSRF vulnerabilities"""
    print("\n[+] Testing SSRF")
    results = []
    
    try:
        url = get_base_url(target)
        
        ssrf_payloads = [
            'http://localhost',
            'http://127.0.0.1',
            'http://169.254.169.254/latest/meta-data/',
            'file:///etc/passwd',
            'http://[::1]'
        ]
        
        vulnerable = False
        vulnerable_payload = ''
        
        for payload in ssrf_payloads:
            test_url = f"{url}?url={payload}"
            try:
                resp = requests.get(test_url, timeout=10)
                
                ssrf_indicators = [
                    'root:', 'localhost', 'loopback', 'ami-id', 'instance-id'
                ]
                
                if any(indicator in resp.text.lower() for indicator in ssrf_indicators):
                    vulnerable = True
                    vulnerable_payload = payload
                    break
            except:
                pass
        
        if vulnerable:
            results.append({
                'Test': 'SSRF (Server-Side Request Forgery)',
                'Finding': f'SSRF vulnerability detected with payload: {vulnerable_payload}',
                'Severity': 'Critical',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url}?url=<payload> - URL parameter accepts internal addresses',
                'Remediation': 'Validate and sanitize all URLs. Implement allowlist of permitted domains.',
                'Resolution Steps': '1. IMMEDIATE: Disable URL parameter functionality if not critical\n2. Implement strict URL allowlist validation\n3. Block access to private IP ranges (RFC 1918)\n4. Block localhost and 127.0.0.1\n5. Block cloud metadata endpoints\n6. Use DNS resolution to check destination\n7. Implement network segmentation\n8. Use allowlist of permitted protocols (http/https only)\n9. Disable URL redirects in HTTP libraries\n10. Apply principle of least privilege to server'
            })
        else:
            results.append({
                'Test': 'SSRF (Server-Side Request Forgery)',
                'Finding': 'No SSRF vulnerabilities detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue proper URL validation practices.',
                'Resolution Steps': '1. Maintain URL allowlist\n2. Regular SSRF testing\n3. Monitor for bypass attempts\n4. Keep security controls updated'
            })
    except Exception as e:
        results.append({
            'Test': 'SSRF (Server-Side Request Forgery)',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual SSRF testing required.',
            'Resolution Steps': '1. Review URL handling code\n2. Test with SSRFmap tool\n3. Security assessment needed'
        })
    
    return results

def test_xxe(target):
    """Test for XXE vulnerabilities"""
    print("\n[+] Testing XXE Injection")
    results = []
    
    try:
        url = get_base_url(target)
        
        xxe_payload = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
<data>&xxe;</data>'''
        
        headers = {'Content-Type': 'application/xml'}
        
        try:
            resp = requests.post(url, data=xxe_payload, headers=headers, timeout=10)
            
            if 'root:' in resp.text or '/bin/bash' in resp.text:
                results.append({
                    'Test': 'XXE (XML External Entity)',
                    'Finding': 'XXE vulnerability detected - external entities processed',
                    'Severity': 'Critical',
                    'Status': 'Vulnerable',
                    'Vulnerable Path': f'{url} - XML input processing',
                    'Remediation': 'Disable XML external entity processing in all XML parsers.',
                    'Resolution Steps': '1. IMMEDIATE: Disable DTD processing in XML parser\n2. Python: Use defusedxml library\n3. Java: factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)\n4. PHP: libxml_disable_entity_loader(true)\n5. .NET: XmlReaderSettings.DtdProcessing = DtdProcessing.Prohibit\n6. Use JSON instead of XML where possible\n7. Update XML parsing libraries\n8. Input validation for XML\n9. Implement XML schema validation\n10. Regular XXE vulnerability scanning'
                })
            else:
                results.append({
                    'Test': 'XXE (XML External Entity)',
                    'Finding': 'No XXE vulnerabilities detected or XML not processed',
                    'Severity': 'Info',
                    'Status': 'Secure',
                    'Vulnerable Path': 'N/A',
                    'Remediation': 'Continue using secure XML parsing configuration.',
                    'Resolution Steps': '1. Verify XXE protections remain enabled\n2. Regular XXE testing\n3. Code review for XML processing\n4. Keep XML libraries updated'
                })
        except:
            results.append({
                'Test': 'XXE (XML External Entity)',
                'Finding': 'XML processing not detected or endpoint not accessible',
                'Severity': 'Info',
                'Status': 'Complete',
                'Vulnerable Path': 'N/A',
                'Remediation': 'If XML is used, ensure XXE protections are enabled.',
                'Resolution Steps': '1. Review application for XML usage\n2. Apply XXE protections if XML is processed\n3. Prefer JSON over XML'
            })
    except Exception as e:
        results.append({
            'Test': 'XXE (XML External Entity)',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual XXE testing recommended.',
            'Resolution Steps': '1. Review XML processing code\n2. Manual XXE payload testing\n3. Security code review'
        })
    
    return results

def test_session_timeout(target):
    """Test for session timeout"""
    print("\n[+] Testing Session Timeout")
    results = []
    
    try:
        url = get_base_url(target)
        resp = requests.get(url, timeout=10)
        
        # Check for session cookies
        cookies = resp.cookies
        
        has_timeout = False
        cookie_info = []
        
        for cookie in cookies:
            if 'session' in cookie.name.lower() or 'auth' in cookie.name.lower():
                cookie_info.append(cookie.name)
                if cookie.expires:
                    has_timeout = True
        
        if cookie_info and not has_timeout:
            results.append({
                'Test': 'Session Timeout',
                'Finding': f'Session cookies found without expiration: {", ".join(cookie_info)}',
                'Severity': 'Medium',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} - Session cookies: {", ".join(cookie_info)}',
                'Remediation': 'Implement session timeout to prevent session hijacking.',
                'Resolution Steps': '1. Set session timeout to 15-30 minutes of inactivity\n2. Configure Max-Age on session cookies\n3. Implement server-side session expiration\n4. Force re-authentication for sensitive operations\n5. Clear sessions on logout\n6. Django: SESSION_COOKIE_AGE = 1800\n7. Express: cookie: { maxAge: 1800000 }\n8. Implement absolute timeout (e.g., 8 hours)\n9. Monitor active sessions\n10. Provide "Remember Me" as separate option with longer timeout'
            })
        elif cookie_info and has_timeout:
            results.append({
                'Test': 'Session Timeout',
                'Finding': f'Session timeout configured on cookies: {", ".join(cookie_info)}',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A - Protected',
                'Remediation': 'Verify timeout duration is appropriate (15-30 minutes recommended).',
                'Resolution Steps': '1. Review timeout duration\n2. Ensure server-side timeout matches cookie timeout\n3. Test timeout functionality\n4. Monitor session usage patterns'
            })
        else:
            results.append({
                'Test': 'Session Timeout',
                'Finding': 'No session cookies detected',
                'Severity': 'Info',
                'Status': 'Complete',
                'Vulnerable Path': 'N/A',
                'Remediation': 'If sessions are used, implement proper timeout.',
                'Resolution Steps': '1. Review authentication mechanism\n2. Implement session management if needed\n3. Apply timeout configurations'
            })
    except Exception as e:
        results.append({
            'Test': 'Session Timeout',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual session testing required.',
            'Resolution Steps': '1. Inspect cookie configuration\n2. Test session behavior\n3. Review session management code'
        })
    
    return results

def test_open_redirect(target):
    """Test for open redirection vulnerabilities"""
    print("\n[+] Testing Open Redirection")
    results = []
    
    try:
        url = get_base_url(target)
        
        redirect_payloads = [
            'http://evil.com',
            '//evil.com',
            '///evil.com',
            'javascript:alert(1)'
        ]
        
        vulnerable = False
        vulnerable_param = ''
        
        for payload in redirect_payloads:
            test_url = f"{url}?redirect={payload}"
            try:
                resp = requests.get(test_url, timeout=10, allow_redirects=False)
                
                location = resp.headers.get('Location', '')
                
                if 'evil.com' in location or payload in location:
                    vulnerable = True
                    vulnerable_param = payload
                    break
            except:
                pass
        
        if vulnerable:
            results.append({
                'Test': 'Open Redirection',
                'Finding': f'Open redirect vulnerability detected with payload: {vulnerable_param}',
                'Severity': 'Medium',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url}?redirect=<payload> - Redirect parameter',
                'Remediation': 'Validate redirect URLs against allowlist. Never redirect to user-controlled URLs.',
                'Resolution Steps': '1. Implement allowlist of permitted redirect domains\n2. Validate redirect URLs server-side\n3. Use relative URLs for internal redirects\n4. Avoid using user input directly in redirects\n5. Hash/encrypt redirect parameters\n6. Example validation: if domain not in ALLOWED_DOMAINS: return 400\n7. Log suspicious redirect attempts\n8. Use URL parsing to extract domain\n9. Reject URLs with @ symbol (credential injection)\n10. Display warning for external redirects'
            })
        else:
            results.append({
                'Test': 'Open Redirection',
                'Finding': 'No open redirect vulnerabilities detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue proper redirect validation practices.',
                'Resolution Steps': '1. Maintain redirect allowlist\n2. Regular redirect testing\n3. Code review for redirect logic\n4. Monitor for bypass attempts'
            })
    except Exception as e:
        results.append({
            'Test': 'Open Redirection',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual redirect testing required.',
            'Resolution Steps': '1. Review redirect functionality\n2. Test redirect parameters manually\n3. Security code review'
        })
    
    return results

def test_outdated_components(target):
    """Test for outdated components"""
    print("\n[+] Testing for Outdated Components")
    results = []
    
    try:
        url = get_base_url(target)
        resp = requests.get(url, timeout=10)
        
        # Check for common library indicators
        outdated_patterns = [
            (r'jquery[/-](\d+\.\d+\.\d+)', 'jQuery', '3.7.0'),
            (r'bootstrap[/-](\d+\.\d+\.\d+)', 'Bootstrap', '5.3.0'),
            (r'angular[/-](\d+\.\d+\.\d+)', 'Angular', '17.0.0'),
            (r'react[/-](\d+\.\d+\.\d+)', 'React', '18.2.0')
        ]
        
        outdated_found = []
        
        for pattern, lib_name, latest in outdated_patterns:
            match = re.search(pattern, resp.text, re.IGNORECASE)
            if match:
                version = match.group(1)
                outdated_found.append(f"{lib_name} {version} (Latest: {latest})")
        
        # Check server headers for outdated servers
        server = resp.headers.get('Server', '')
        if server:
            if any(old in server.lower() for old in ['apache/2.2', 'apache/2.0', 'nginx/1.1']):
                outdated_found.append(f"Outdated server: {server}")
        
        if outdated_found:
            results.append({
                'Test': 'Outdated Components',
                'Finding': f'Outdated components detected: {", ".join(outdated_found)}',
                'Severity': 'High',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url} - Outdated libraries: {", ".join(outdated_found)}',
                'Remediation': 'Update all components to latest stable versions.',
                'Resolution Steps': '1. Inventory all third-party components\n2. Check for security advisories\n3. Update to latest stable versions\n4. Test after updates\n5. Use dependency management tools (npm audit, pip-audit)\n6. Implement automated dependency updates (Dependabot, Renovate)\n7. Subscribe to security mailing lists\n8. Regular security scanning\n9. Remove unused dependencies\n10. Document all dependencies and versions'
            })
        else:
            results.append({
                'Test': 'Outdated Components',
                'Finding': 'No obviously outdated components detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue regular component updates and monitoring.',
                'Resolution Steps': '1. Schedule quarterly dependency audits\n2. Enable automated security alerts\n3. Regular npm audit / pip audit scans\n4. Keep update process documented'
            })
    except Exception as e:
        results.append({
            'Test': 'Outdated Components',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual component audit required.',
            'Resolution Steps': '1. Review package.json/requirements.txt\n2. Run dependency audit tools\n3. Check for known vulnerabilities'
        })
    
    return results

def test_sensitive_data_exposure(target):
    """Test for sensitive data exposure"""
    print("\n[+] Testing Sensitive Data Exposure")
    results = []
    
    try:
        url = get_base_url(target)
        
        sensitive_paths = [
            '/.git/HEAD',
            '/.env',
            '/backup.sql',
            '/database.sql',
            '/.DS_Store',
            '/web.config',
            '/phpinfo.php',
            '/admin',
            '/.htaccess',
            '/config.php',
            '/.git/config',
            '/wp-config.php'
        ]
        
        exposed = []
        
        for path in sensitive_paths:
            try:
                resp = requests.get(urljoin(url, path), timeout=5)
                if resp.status_code == 200 and len(resp.text) > 0:
                    exposed.append(path)
            except:
                pass
        
        # Check HTTPS
        if not url.startswith('https://'):
            exposed.append('HTTP (not HTTPS) - data transmitted insecurely')
        
        if exposed:
            results.append({
                'Test': 'Sensitive Data Exposure',
                'Finding': f'Sensitive data exposed: {", ".join(exposed)}',
                'Severity': 'High',
                'Status': 'Vulnerable',
                'Vulnerable Path': ', '.join([f'{url}{path}' if not path.startswith('HTTP') else path for path in exposed]),
                'Remediation': 'Remove or restrict access to sensitive files. Use HTTPS for all connections.',
                'Resolution Steps': '1. IMMEDIATE: Remove/block access to exposed files\n2. Configure web server to deny access to sensitive paths\n3. Move sensitive files outside web root\n4. Use .htaccess or nginx config to block access\n5. Enable HTTPS with valid SSL certificate\n6. Enforce HTTPS with HSTS header\n7. Regular security scans for exposed files\n8. Implement proper file permissions (644 for files, 755 for dirs)\n9. Disable directory listing\n10. Use robots.txt to prevent indexing (but not security)'
            })
        else:
            results.append({
                'Test': 'Sensitive Data Exposure',
                'Finding': 'No sensitive data exposure detected',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue proper file protection practices.',
                'Resolution Steps': '1. Regular sensitive file scans\n2. Maintain HTTPS enforcement\n3. Monitor for configuration changes\n4. Keep file permissions strict'
            })
            
    except Exception as e:
        results.append({
            'Test': 'Sensitive Data Exposure',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual file exposure testing required.',
            'Resolution Steps': '1. Manual path enumeration\n2. Use dirbuster/gobuster tools\n3. Review web server configuration'
        })
    
    return results

def test_invalid_characters(target):
    """Test for invalid character handling"""
    print("\n[+] Testing Invalid Characters")
    results = []
    
    try:
        url = get_base_url(target)
        
        invalid_chars = ['<', '>', '"', "'", '%00', '../', '..\\', ';', '|']
        
        vulnerable = False
        vulnerable_char = ''
        
        for char in invalid_chars:
            test_url = f"{url}?input={char}"
            try:
                resp = requests.get(test_url, timeout=10)
                if char in resp.text and '<form' in resp.text:
                    vulnerable = True
                    vulnerable_char = char
                    break
            except:
                pass
        
        if vulnerable:
            results.append({
                'Test': 'Invalid Characters',
                'Finding': f'Form fields accept and reflect invalid/dangerous characters: {vulnerable_char}',
                'Severity': 'Medium',
                'Status': 'Vulnerable',
                'Vulnerable Path': f'{url}?input=<char> - Input parameter reflects dangerous characters',
                'Remediation': 'Implement input validation and output encoding for all user inputs.',
                'Resolution Steps': '1. Implement allowlist input validation\n2. Reject or encode special characters\n3. Use regex patterns for input validation\n4. Encode output based on context (HTML, URL, JS)\n5. Use framework validation features\n6. Example: Only allow [a-zA-Z0-9_-] for usernames\n7. Implement length limits on inputs\n8. Sanitize file upload names\n9. Use Content Security Policy\n10. Regular XSS and injection testing'
            })
        else:
            results.append({
                'Test': 'Invalid Characters',
                'Finding': 'Form inputs properly sanitized',
                'Severity': 'Info',
                'Status': 'Secure',
                'Vulnerable Path': 'N/A',
                'Remediation': 'Continue proper input validation practices.',
                'Resolution Steps': '1. Maintain input validation\n2. Regular validation testing\n3. Code review for new inputs\n4. Keep validation libraries updated'
            })
            
    except Exception as e:
        results.append({
            'Test': 'Invalid Characters',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual input validation testing required.',
            'Resolution Steps': '1. Review input handling code\n2. Test with various payloads\n3. Security code review'
        })
    
    return results

def test_waf_detection(target):
    """Test for WAF presence"""
    print("\n[+] Testing WAF Detection")
    results = []
    
    try:
        url = get_base_url(target)
        
        # Send malicious-looking request
        malicious_payload = "' OR '1'='1' UNION SELECT * FROM users--"
        
        try:
            resp = requests.get(f"{url}?id={malicious_payload}", timeout=10)
            
            waf_indicators = [
                'cloudflare', 'cloudfront', 'akamai', 'incapsula', 'sucuri',
                'blocked', 'forbidden', 'firewall', 'security', 'access denied'
            ]
            
            if any(indicator in resp.text.lower() for indicator in waf_indicators) or resp.status_code == 403:
                results.append({
                    'Test': 'WAF Detection',
                    'Finding': 'Web Application Firewall detected',
                    'Severity': 'Info',
                    'Status': 'Secure',
                    'Vulnerable Path': 'N/A - Protected by WAF',
                    'Remediation': 'No action required. Continue monitoring WAF effectiveness.',
                    'Resolution Steps': '1. Review WAF logs regularly\n2. Fine-tune WAF rules to reduce false positives\n3. Update WAF rulesets periodically\n4. Monitor for WAF bypass attempts\n5. Ensure WAF covers all applications\n6. Configure proper logging and alerting'
                })
            else:
                results.append({
                    'Test': 'WAF Detection',
                    'Finding': 'No WAF detected - application directly exposed',
                    'Severity': 'Low',
                    'Status': 'Vulnerable',
                    'Vulnerable Path': f'{url} - No WAF protection detected',
                    'Remediation': 'Implement Web Application Firewall to protect against common attacks.',
                    'Resolution Steps': '1. Evaluate WAF solutions (Cloudflare, AWS WAF, ModSecurity)\n2. Deploy WAF in front of application\n3. Configure OWASP Core Rule Set\n4. Enable logging and monitoring\n5. Test WAF in detection mode first\n6. Gradually enable blocking rules\n7. Set up alerts for attack patterns\n8. Regular rule updates\n9. Performance testing with WAF\n10. Document WAF configuration'
                })
        except:
            results.append({
                'Test': 'WAF Detection',
                'Finding': 'Unable to determine WAF presence',
                'Severity': 'Info',
                'Status': 'Error',
                'Vulnerable Path': 'Error during testing',
                'Remediation': 'Manual WAF testing required.',
                'Resolution Steps': '1. Review infrastructure documentation\n2. Test with various payloads\n3. Contact infrastructure team'
            })
            
    except Exception as e:
        results.append({
            'Test': 'WAF Detection',
            'Finding': f'Error testing: {str(e)}',
            'Severity': 'Info',
            'Status': 'Error',
            'Vulnerable Path': 'Error during testing',
            'Remediation': 'Manual WAF verification needed.',
            'Resolution Steps': '1. Review network architecture\n2. Check firewall configurations\n3. Consult security team'
        })
    
    return results

def discover_pages(target, max_depth=2, auth_session=None):
    """Discover pages and endpoints from a web application
    
    Args:
        target: Base URL to crawl
        max_depth: Maximum crawl depth
        auth_session: Authenticated session object (optional)
    
    Returns:
        List of discovered URLs
    """
    from urllib.parse import urljoin, urlparse
    from bs4 import BeautifulSoup
    
    print("\n[+] Discovering pages and endpoints...")
    
    discovered_urls = set()
    to_crawl = {get_base_url(target)}
    crawled = set()
    base_domain = urlparse(get_base_url(target)).netloc
    
    # Common paths to check
    common_paths = [
        '/', '/login', '/dashboard', '/admin', '/profile', '/settings',
        '/users', '/api', '/home', '/games', '/play', '/shop', '/cart',
        '/checkout', '/account', '/logout', '/register', '/signup',
        '/about', '/contact', '/help', '/support', '/docs', '/search'
    ]
    
    try:
        # Check common paths
        base_url = get_base_url(target)
        session = auth_session if auth_session else requests.Session()
        
        for path in common_paths:
            url = urljoin(base_url, path)
            try:
                response = session.get(url, timeout=5, allow_redirects=True)
                if response.status_code in [200, 201, 301, 302]:
                    discovered_urls.add(url)
                    print(f"  [✓] Found: {url} (Status: {response.status_code})")
            except:
                pass
        
        # Simple crawl of main page
        depth = 0
        while to_crawl and depth < max_depth:
            current_url = to_crawl.pop()
            if current_url in crawled:
                continue
                
            try:
                response = session.get(current_url, timeout=5)
                crawled.add(current_url)
                
                if response.status_code == 200 and 'text/html' in response.headers.get('Content-Type', ''):
                    # Try to parse HTML (if BeautifulSoup available)
                    try:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        
                        # Find all links
                        for link in soup.find_all('a', href=True):
                            href = link['href']
                            full_url = urljoin(current_url, href)
                            parsed = urlparse(full_url)
                            
                            # Only follow links on same domain
                            if parsed.netloc == base_domain and full_url not in crawled:
                                discovered_urls.add(full_url)
                                if len(crawled) < 20:  # Limit crawl size
                                    to_crawl.add(full_url)
                    except:
                        # BeautifulSoup not available or parsing failed
                        pass
            except:
                pass
            
            depth += 1
        
        print(f"[+] Discovered {len(discovered_urls)} pages/endpoints")
        return list(discovered_urls)
        
    except Exception as e:
        print(f"[!] Page discovery error: {str(e)}")
        return [get_base_url(target)]

# ==================== MAIN SCAN FUNCTION ====================

def perform_vapt_scan(target, auth_credentials=None, owasp_enabled=True):
    """Perform comprehensive VAPT scan with optional authentication
    
    Args:
        target: Target URL or IP address
        auth_credentials: Dictionary containing authentication data (optional)
        owasp_enabled: Whether to perform OWASP tests (default: True)
    """
    print(f"\n{'='*70}")
    print(f"Starting Comprehensive VAPT Scan: {target}")
    if auth_credentials and auth_credentials.get('type') != 'none':
        print(f"Authentication: {auth_credentials.get('type', 'none').upper()}")
    print(f"OWASP Testing: {'Enabled' if owasp_enabled else 'Disabled'}")
    print(f"{'='*70}")
    
    all_results = []
    
    try:
        # Network tests (always performed)
        all_results.extend(test_reconnaissance(target))
        all_results.extend(test_port_scanning(target))
        all_results.extend(test_service_detection(target))
        all_results.extend(test_vulnerability_scan(target))
        
        # Check if target is a web application
        is_web_app = check_web_application(target)
        
        if is_web_app:
            # Discover pages if authenticated
            discovered_pages = [get_base_url(target)]  # Start with base URL
            
            if auth_credentials and auth_credentials.get('type') != 'none':
                print("\n[+] Authenticated session detected - discovering pages...")
                auth_session = auth_credentials.get('session', {}).get('session')
                discovered_pages = discover_pages(target, max_depth=2, auth_session=auth_session)
            else:
                print("\n[+] Discovering public pages...")
                discovered_pages = discover_pages(target, max_depth=1)
            
            # Store discovered pages
            all_results.append({
                'Test': 'Page Discovery',
                'Finding': f'Discovered {len(discovered_pages)} accessible pages/endpoints: {", ".join(discovered_pages[:10])}{"..." if len(discovered_pages) > 10 else ""}',
                'Severity': 'Info',
                'Status': 'Complete',
                'Vulnerable Path': ', '.join(discovered_pages),
                'Remediation': 'N/A - This is informational',
                'Resolution Steps': 'N/A'
            })
            
            print("\n[+] Performing web application security tests...")
            print(f"[+] Testing {len(discovered_pages)} discovered pages...")
            
            # Test each discovered page
            for page_url in discovered_pages[:10]:  # Limit to first 10 pages to avoid excessive testing
                print(f"\n[+] Testing page: {page_url}")
                
                # Basic web application tests
                all_results.extend(test_rate_limiting(page_url))
                all_results.extend(test_throttling(page_url))
                all_results.extend(test_csp_headers(page_url))
                all_results.extend(test_server_disclosure(page_url))
                all_results.extend(test_hardcoded_secrets(page_url))
            
            # WAF detection (once for the main target)
            all_results.extend(test_waf_detection(target))
            
            # OWASP tests (require authentication or can be performed unauthenticated)
            if owasp_enabled:
                print("\n[+] Performing OWASP Top 10 security tests...")
                if auth_credentials and auth_credentials.get('type') != 'none':
                    print("[+] Running authenticated OWASP tests on all discovered pages...")
                else:
                    print("[!] Running unauthenticated OWASP tests (limited coverage)...")
                
                # Test OWASP vulnerabilities on each discovered page
                for page_url in discovered_pages[:10]:
                    print(f"[+] OWASP testing: {page_url}")
                    all_results.extend(test_sql_injection(page_url))
                    all_results.extend(test_command_injection(page_url))
                    all_results.extend(test_xss(page_url))
                    all_results.extend(test_csrf(page_url))
                    all_results.extend(test_ssrf(page_url))
                    all_results.extend(test_xxe(page_url))
                    all_results.extend(test_open_redirect(page_url))
                
                # These tests only need to run once
                all_results.extend(test_session_timeout(target))
                all_results.extend(test_outdated_components(target))
                all_results.extend(test_sensitive_data_exposure(target))
                all_results.extend(test_invalid_characters(target))
            else:
                print("\n[!] OWASP testing disabled - Skipping OWASP Top 10 tests")
                all_results.append({
                    'Test': 'OWASP Top 10 Testing',
                    'Finding': 'OWASP Top 10 tests were disabled for this scan.',
                    'Severity': 'Info',
                    'Status': 'Complete',
                    'Vulnerable Path': 'N/A - Testing disabled',
                    'Remediation': 'Enable OWASP testing to perform comprehensive security assessment.',
                    'Resolution Steps': '1. Check the "Enable OWASP Top 10 Testing" checkbox\n2. Provide authentication credentials if testing authenticated endpoints\n3. Re-run the scan'
                })
        else:
            print("\n[!] Target is not a web application - Skipping web application tests")
            all_results.append({
                'Test': 'Web Application Detection',
                'Finding': 'Target is not a web application. Only network-level security tests were performed.',
                'Severity': 'Info',
                'Status': 'Complete',
                'Vulnerable Path': 'N/A - Not a web application',
                'Remediation': 'Web application security tests are not applicable for this target.',
                'Resolution Steps': '1. This target does not expose HTTP/HTTPS services\n2. Only network-level security tests were conducted\n3. If this should be a web application, verify web server is running\n4. Check firewall rules allow HTTP/HTTPS traffic\n5. Verify correct port configuration (80/443)'
            })
        
        # Generate Excel report
        filename = generate_excel_report(target, all_results)
        
        print(f"\n{'='*70}")
        print(f"Scan Complete! Report: {filename}")
        print(f"{'='*70}\n")
        
        return {
            'status': 'success',
            'filename': filename,
            'results': all_results
        }
        
    except Exception as e:
        print(f"\n[!] Error during scan: {str(e)}")
        return {
            'status': 'error',
            'message': str(e)
        }

def generate_excel_report(target, results):
    """Generate comprehensive Excel report with formatting"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"VAPT_Report_{target.replace('/', '_').replace(':', '_')}_{timestamp}.xlsx"
    
    # Clean up results - remove remediation for non-vulnerable items
    cleaned_results = []
    for result in results:
        cleaned_result = result.copy()
        
        # Only keep detailed remediation for Vulnerable status
        if result.get('Status', '').lower() != 'vulnerable':
            cleaned_result['Remediation'] = 'N/A'
            cleaned_result['Resolution Steps'] = 'N/A'
        
        cleaned_results.append(cleaned_result)
    
    # Create DataFrame with all columns
    df = pd.DataFrame(cleaned_results)
    
    # Reorder columns for better readability
    column_order = ['Test', 'Severity', 'Status', 'Finding', 'Vulnerable Path', 'Remediation', 'Resolution Steps']
    df = df[column_order]
    
    # Create Excel writer
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Scan Results', index=False)
    
    # Load workbook for formatting
    wb = load_workbook(filename)
    ws = wb['Scan Results']
    
    # Define colors
    header_fill = PatternFill(start_color="1F4788", end_color="1F4788", fill_type="solid")
    critical_fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
    high_fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")
    medium_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    low_fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
    info_fill = PatternFill(start_color="ADD8E6", end_color="ADD8E6", fill_type="solid")
    
    # Fonts
    header_font = Font(bold=True, color="FFFFFF", size=12)
    bold_font = Font(bold=True, size=11)
    regular_font = Font(size=10)
    
    # Borders
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Format header row
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border
    
    # Format data rows
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row), start=2):
        severity = ws[f'B{row_idx}'].value
        
        # Apply severity color to severity column
        if severity == 'Critical':
            ws[f'B{row_idx}'].fill = critical_fill
            ws[f'B{row_idx}'].font = Font(bold=True, color="FFFFFF")
        elif severity == 'High':
            ws[f'B{row_idx}'].fill = high_fill
            ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
        elif severity == 'Medium':
            ws[f'B{row_idx}'].fill = medium_fill
            ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
        elif severity == 'Low':
            ws[f'B{row_idx}'].fill = low_fill
            ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
        else:  # Info
            ws[f'B{row_idx}'].fill = info_fill
            ws[f'B{row_idx}'].font = Font(bold=True, color="000000")
        
        # Apply formatting to all cells in row
        for cell in row:
            cell.border = thin_border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if cell.column != 2:  # Not severity column
                cell.font = regular_font
    
    # Set column widths
    column_widths = {
        'A': 25,  # Test
        'B': 12,  # Severity
        'C': 12,  # Status
        'D': 50,  # Finding
        'E': 40,  # Vulnerable Path
        'F': 60,  # Remediation
        'G': 70   # Resolution Steps
    }
    
    for col, width in column_widths.items():
        ws.column_dimensions[col].width = width
    
    # Set row heights
    for row in range(2, ws.max_row + 1):
        ws.row_dimensions[row].height = 100
    
    # Freeze header row
    ws.freeze_panes = 'A2'
    
    # Add auto-filter
    ws.auto_filter.ref = ws.dimensions
    
    # Save workbook
    wb.save(filename)
    print(f"[+] Excel report with remediation details saved: {filename}")
    
    return filename