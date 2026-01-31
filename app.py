# from flask import Flask, render_template, request, jsonify, send_file
# import os
# import requests
# import base64
# from vapt_auto import perform_vapt_scan

# app = Flask(__name__)

# # Store scan results and authentication sessions
# scan_results = {}
# auth_sessions = {}

# @app.route('/')
# def index():
#     """Render main page"""
#     return render_template('index.html')

# @app.route('/test-auth', methods=['POST'])
# def test_auth():
#     """Test authentication credentials"""
#     try:
#         data = request.get_json()
#         target = data.get('target', '').strip()
#         auth_type = data.get('auth_type', 'none')
#         auth_data = data.get('auth_data', {})

#         if not target:
#             return jsonify({
#                 'status': 'error',
#                 'message': 'Please enter a valid target URL'
#             })

#         print(f"\n[*] Testing authentication for: {target}")
#         print(f"[*] Auth type: {auth_type}")

#         # Prepare base URL
#         if not target.startswith(('http://', 'https://')):
#             target = f"http://{target}"

#         # Test authentication based on type
#         session = requests.Session()
        
#         try:
#             if auth_type == 'form':
#                 # Form-based authentication
#                 login_url = auth_data.get('login_url', '').strip()
#                 username = auth_data.get('username', '').strip()
#                 password = auth_data.get('password', '').strip()
#                 username_field = auth_data.get('username_field', 'username')
#                 password_field = auth_data.get('password_field', 'password')
#                 success_indicator = auth_data.get('success_indicator', '').strip()

#                 if not all([login_url, username, password]):
#                     return jsonify({
#                         'status': 'error',
#                         'message': 'Please fill in all required fields (Login URL, Username, Password)'
#                     })

#                 # Perform login
#                 login_data = {
#                     username_field: username,
#                     password_field: password
#                 }

#                 response = session.post(login_url, data=login_data, allow_redirects=True, timeout=15)
                
#                 # Check if login was successful
#                 if response.status_code == 200:
#                     # Check for success indicator if provided
#                     if success_indicator:
#                         if success_indicator.lower() in response.text.lower():
#                             print("[✓] Form authentication successful")
#                             # Store session for later use
#                             auth_sessions[target] = {
#                                 'type': 'form',
#                                 'session': session,
#                                 'cookies': session.cookies.get_dict()
#                             }
#                             return jsonify({
#                                 'status': 'success',
#                                 'message': 'Authentication successful! Found success indicator in response.'
#                             })
#                         else:
#                             return jsonify({
#                                 'status': 'error',
#                                 'message': f'Login failed: Success indicator "{success_indicator}" not found in response'
#                             })
#                     else:
#                         # No success indicator, assume success based on status code
#                         print("[✓] Form authentication completed")
#                         auth_sessions[target] = {
#                             'type': 'form',
#                             'session': session,
#                             'cookies': session.cookies.get_dict()
#                         }
#                         return jsonify({
#                             'status': 'success',
#                             'message': 'Authentication appears successful (status 200). Consider adding a success indicator for better validation.'
#                         })
#                 else:
#                     return jsonify({
#                         'status': 'error',
#                         'message': f'Login failed with status code: {response.status_code}'
#                     })

#             elif auth_type == 'basic':
#                 # HTTP Basic Authentication
#                 username = auth_data.get('username', '').strip()
#                 password = auth_data.get('password', '').strip()

#                 if not all([username, password]):
#                     return jsonify({
#                         'status': 'error',
#                         'message': 'Please fill in both username and password'
#                     })

#                 # Test basic auth
#                 response = requests.get(target, auth=(username, password), timeout=15)
                
#                 if response.status_code in [200, 201, 204]:
#                     print("[✓] Basic authentication successful")
#                     auth_sessions[target] = {
#                         'type': 'basic',
#                         'username': username,
#                         'password': password
#                     }
#                     return jsonify({
#                         'status': 'success',
#                         'message': 'HTTP Basic Authentication successful!'
#                     })
#                 elif response.status_code == 401:
#                     return jsonify({
#                         'status': 'error',
#                         'message': 'Authentication failed: Invalid credentials (401 Unauthorized)'
#                     })
#                 else:
#                     return jsonify({
#                         'status': 'error',
#                         'message': f'Authentication test returned status code: {response.status_code}'
#                     })

#             elif auth_type == 'bearer':
#                 # Bearer Token Authentication
#                 token = auth_data.get('token', '').strip()

#                 if not token:
#                     return jsonify({
#                         'status': 'error',
#                         'message': 'Please provide a bearer token'
#                     })

#                 # Test bearer token
#                 headers = {'Authorization': f'Bearer {token}'}
#                 response = requests.get(target, headers=headers, timeout=15)
                
#                 if response.status_code in [200, 201, 204]:
#                     print("[✓] Bearer token authentication successful")
#                     auth_sessions[target] = {
#                         'type': 'bearer',
#                         'token': token
#                     }
#                     return jsonify({
#                         'status': 'success',
#                         'message': 'Bearer Token Authentication successful!'
#                     })
#                 elif response.status_code == 401:
#                     return jsonify({
#                         'status': 'error',
#                         'message': 'Authentication failed: Invalid or expired token (401 Unauthorized)'
#                     })
#                 else:
#                     return jsonify({
#                         'status': 'error',
#                         'message': f'Authentication test returned status code: {response.status_code}'
#                     })

#             elif auth_type == 'custom':
#                 # Custom Headers Authentication
#                 try:
#                     custom_headers = auth_data.get('headers', {})
                    
#                     if not custom_headers:
#                         return jsonify({
#                             'status': 'error',
#                             'message': 'Please provide custom headers in JSON format'
#                         })

#                     # Test custom headers
#                     response = requests.get(target, headers=custom_headers, timeout=15)
                    
#                     if response.status_code in [200, 201, 204]:
#                         print("[✓] Custom headers authentication successful")
#                         auth_sessions[target] = {
#                             'type': 'custom',
#                             'headers': custom_headers
#                         }
#                         return jsonify({
#                             'status': 'success',
#                             'message': 'Custom Headers Authentication successful!'
#                         })
#                     elif response.status_code == 401:
#                         return jsonify({
#                             'status': 'error',
#                             'message': 'Authentication failed: Invalid headers (401 Unauthorized)'
#                         })
#                     else:
#                         return jsonify({
#                             'status': 'error',
#                             'message': f'Authentication test returned status code: {response.status_code}'
#                         })
#                 except Exception as e:
#                     return jsonify({
#                         'status': 'error',
#                         'message': f'Invalid custom headers format: {str(e)}'
#                     })

#             else:
#                 return jsonify({
#                     'status': 'error',
#                     'message': 'Invalid authentication type'
#                 })

#         except requests.exceptions.Timeout:
#             return jsonify({
#                 'status': 'error',
#                 'message': 'Authentication test timed out. Please check the target URL and try again.'
#             })
#         except requests.exceptions.ConnectionError:
#             return jsonify({
#                 'status': 'error',
#                 'message': 'Could not connect to target. Please verify the URL is correct and accessible.'
#             })
#         except Exception as e:
#             return jsonify({
#                 'status': 'error',
#                 'message': f'Authentication test failed: {str(e)}'
#             })

#     except Exception as e:
#         print(f"[!] Error: {str(e)}")
#         return jsonify({
#             'status': 'error',
#             'message': f'Authentication test failed: {str(e)}'
#         })

# @app.route('/scan', methods=['POST'])
# def scan():
#     """Handle scan requests"""
#     try:
#         data = request.get_json()
#         target = data.get('target', '').strip()
#         auth_type = data.get('auth_type', 'none')
#         auth_data = data.get('auth_data', {})
#         owasp_enabled = data.get('owasp_enabled', True)

#         if not target:
#             return jsonify({
#                 'status': 'error',
#                 'message': 'Please enter a valid target URL or IP address'
#             })

#         print(f"\n[*] Starting scan for: {target}")
#         print(f"[*] Authentication type: {auth_type}")
#         print(f"[*] OWASP testing: {'Enabled' if owasp_enabled else 'Disabled'}")
        
#         # Prepare authentication credentials if provided
#         auth_credentials = None
#         if auth_type != 'none' and auth_data:
#             auth_credentials = {
#                 'type': auth_type,
#                 'data': auth_data,
#                 'session': auth_sessions.get(target)
#             }
        
#         # Perform scan with authentication
#         result = perform_vapt_scan(
#             target,
#             auth_credentials=auth_credentials,
#             owasp_enabled=owasp_enabled
#         )

#         if result['status'] == 'success':
#             # Store filename for download
#             scan_results['last_file'] = result['filename']
            
#             print(f"[+] Scan completed: {result['filename']}")
            
#             return jsonify({
#                 'status': 'success',
#                 'filename': result['filename'],
#                 'results': result['results']
#             })
#         else:
#             return jsonify(result)

#     except Exception as e:
#         print(f"[!] Error: {str(e)}")
#         return jsonify({
#             'status': 'error',
#             'message': f'Scan failed: {str(e)}'
#         })

# @app.route('/download')
# def download():
#     """Handle report downloads"""
#     try:
#         filename = scan_results.get('last_file')
        
#         if not filename:
#             return jsonify({
#                 'status': 'error',
#                 'message': 'No report available for download'
#             })
        
#         if not os.path.exists(filename):
#             return jsonify({
#                 'status': 'error',
#                 'message': 'Report file not found'
#             })
        
#         return send_file(
#             filename,
#             as_attachment=True,
#             download_name=filename
#         )

#     except Exception as e:
#         return jsonify({
#             'status': 'error',
#             'message': f'Download failed: {str(e)}'
#         })

# if __name__ == '__main__':
#     print("=" * 80)
#     print("              ADVANCED VAPT SCANNER PRO WITH AUTHENTICATION")
#     print("          Vulnerability Assessment & Penetration Testing Tool")
#     print("=" * 80)
#     print("\n[+] Features:")
#     print("    • Network Security Testing (DNS, Ports, Services, Vulnerabilities)")
#     print("    • Web Application Security Testing")
#     print("    • OWASP Top 10 Security Tests (with authentication)")
#     print("    • Multiple Authentication Methods (Form, Basic, Bearer, Custom)")
#     print("    • Comprehensive Excel Reports with Remediation Steps")
#     print("\n[+] Server starting...")
#     print("[+] Access the scanner at: http://localhost:5000")
#     print("[+] Press Ctrl+C to stop the server\n")
#     print("=" * 80)
#     print("\n⚠️  LEGAL NOTICE: Only scan systems you own or have permission to test!")
#     print("=" * 80 + "\n")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)


from flask import Flask, render_template, request, jsonify, send_file
import os
import requests
import base64
from vapt_auto import perform_vapt_scan

app = Flask(__name__)

# Store scan results and authentication sessions
scan_results = {}
auth_sessions = {}

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/test-auth', methods=['POST'])
def test_auth():
    """Test authentication credentials"""
    try:
        data = request.get_json()
        target = data.get('target', '').strip()
        auth_type = data.get('auth_type', 'none')
        auth_data = data.get('auth_data', {})

        if not target:
            return jsonify({
                'status': 'error',
                'message': 'Please enter a valid target URL'
            })

        print(f"\n[*] Testing authentication for: {target}")
        print(f"[*] Auth type: {auth_type}")

        # Prepare base URL
        if not target.startswith(('http://', 'https://')):
            target = f"http://{target}"

        # Test authentication based on type
        session = requests.Session()
        
        try:
            if auth_type == 'form':
                # Form-based authentication
                login_url = auth_data.get('login_url', '').strip()
                username = auth_data.get('username', '').strip()
                password = auth_data.get('password', '').strip()
                username_field = auth_data.get('username_field', 'username')
                password_field = auth_data.get('password_field', 'password')
                success_indicator = auth_data.get('success_indicator', '').strip()

                if not all([login_url, username, password]):
                    return jsonify({
                        'status': 'error',
                        'message': 'Please fill in all required fields (Login URL, Username, Password)'
                    })

                # Perform login
                login_data = {
                    username_field: username,
                    password_field: password
                }

                response = session.post(login_url, data=login_data, allow_redirects=True, timeout=15)
                
                # Multiple ways to check if login was successful
                login_success = False
                success_reason = ""
                
                # Check 1: Status code is OK
                if response.status_code == 200:
                    # Check 2: Success indicator if provided
                    if success_indicator:
                        if success_indicator.lower() in response.text.lower():
                            login_success = True
                            success_reason = f'Found success indicator "{success_indicator}" in response'
                        else:
                            # Even if indicator not found, check other signs
                            # Check for common failure indicators
                            failure_indicators = ['invalid', 'incorrect', 'wrong', 'failed', 'error', 'login']
                            has_failure = any(indicator in response.text.lower() for indicator in failure_indicators)
                            
                            if not has_failure:
                                # No failure indicators, probably successful
                                login_success = True
                                success_reason = f'No failure indicators found. Success indicator "{success_indicator}" may be on a different page.'
                    else:
                        # No success indicator provided
                        # Check if we have session cookies (common sign of success)
                        if session.cookies:
                            login_success = True
                            success_reason = 'Session cookies received (usually indicates successful login)'
                        else:
                            # Check for failure indicators
                            failure_indicators = ['invalid', 'incorrect', 'wrong', 'failed', 'error', 'bad credentials']
                            has_failure = any(indicator in response.text.lower() for indicator in failure_indicators)
                            
                            if not has_failure:
                                login_success = True
                                success_reason = 'Status 200 received, no obvious failure indicators'
                            else:
                                login_success = False
                                success_reason = 'Found failure indicators in response'
                
                if login_success:
                    print(f"[✓] Form authentication successful - {success_reason}")
                    auth_sessions[target] = {
                        'type': 'form',
                        'session': session,
                        'cookies': session.cookies.get_dict()
                    }
                    return jsonify({
                        'status': 'success',
                        'message': f'Authentication successful! {success_reason}'
                    })
                else:
                    return jsonify({
                        'status': 'error',
                        'message': f'Login failed: {success_reason if success_reason else "Status code: " + str(response.status_code)}'
                    })

            elif auth_type == 'basic':
                # HTTP Basic Authentication
                username = auth_data.get('username', '').strip()
                password = auth_data.get('password', '').strip()

                if not all([username, password]):
                    return jsonify({
                        'status': 'error',
                        'message': 'Please fill in both username and password'
                    })

                # Test basic auth
                response = requests.get(target, auth=(username, password), timeout=15)
                
                if response.status_code in [200, 201, 204]:
                    print("[✓] Basic authentication successful")
                    auth_sessions[target] = {
                        'type': 'basic',
                        'username': username,
                        'password': password
                    }
                    return jsonify({
                        'status': 'success',
                        'message': 'HTTP Basic Authentication successful!'
                    })
                elif response.status_code == 401:
                    return jsonify({
                        'status': 'error',
                        'message': 'Authentication failed: Invalid credentials (401 Unauthorized)'
                    })
                else:
                    return jsonify({
                        'status': 'error',
                        'message': f'Authentication test returned status code: {response.status_code}'
                    })

            elif auth_type == 'bearer':
                # Bearer Token Authentication
                token = auth_data.get('token', '').strip()

                if not token:
                    return jsonify({
                        'status': 'error',
                        'message': 'Please provide a bearer token'
                    })

                # Test bearer token
                headers = {'Authorization': f'Bearer {token}'}
                response = requests.get(target, headers=headers, timeout=15)
                
                if response.status_code in [200, 201, 204]:
                    print("[✓] Bearer token authentication successful")
                    auth_sessions[target] = {
                        'type': 'bearer',
                        'token': token
                    }
                    return jsonify({
                        'status': 'success',
                        'message': 'Bearer Token Authentication successful!'
                    })
                elif response.status_code == 401:
                    return jsonify({
                        'status': 'error',
                        'message': 'Authentication failed: Invalid or expired token (401 Unauthorized)'
                    })
                else:
                    return jsonify({
                        'status': 'error',
                        'message': f'Authentication test returned status code: {response.status_code}'
                    })

            elif auth_type == 'custom':
                # Custom Headers Authentication
                try:
                    custom_headers = auth_data.get('headers', {})
                    
                    if not custom_headers:
                        return jsonify({
                            'status': 'error',
                            'message': 'Please provide custom headers in JSON format'
                        })

                    # Test custom headers
                    response = requests.get(target, headers=custom_headers, timeout=15)
                    
                    if response.status_code in [200, 201, 204]:
                        print("[✓] Custom headers authentication successful")
                        auth_sessions[target] = {
                            'type': 'custom',
                            'headers': custom_headers
                        }
                        return jsonify({
                            'status': 'success',
                            'message': 'Custom Headers Authentication successful!'
                        })
                    elif response.status_code == 401:
                        return jsonify({
                            'status': 'error',
                            'message': 'Authentication failed: Invalid headers (401 Unauthorized)'
                        })
                    else:
                        return jsonify({
                            'status': 'error',
                            'message': f'Authentication test returned status code: {response.status_code}'
                        })
                except Exception as e:
                    return jsonify({
                        'status': 'error',
                        'message': f'Invalid custom headers format: {str(e)}'
                    })

            else:
                return jsonify({
                    'status': 'error',
                    'message': 'Invalid authentication type'
                })

        except requests.exceptions.Timeout:
            return jsonify({
                'status': 'error',
                'message': 'Authentication test timed out. Please check the target URL and try again.'
            })
        except requests.exceptions.ConnectionError:
            return jsonify({
                'status': 'error',
                'message': 'Could not connect to target. Please verify the URL is correct and accessible.'
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Authentication test failed: {str(e)}'
            })

    except Exception as e:
        print(f"[!] Error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Authentication test failed: {str(e)}'
        })

@app.route('/scan', methods=['POST'])
def scan():
    """Handle scan requests"""
    try:
        data = request.get_json()
        target = data.get('target', '').strip()
        auth_type = data.get('auth_type', 'none')
        auth_data = data.get('auth_data', {})
        owasp_enabled = data.get('owasp_enabled', True)

        if not target:
            return jsonify({
                'status': 'error',
                'message': 'Please enter a valid target URL or IP address'
            })

        print(f"\n[*] Starting scan for: {target}")
        print(f"[*] Authentication type: {auth_type}")
        print(f"[*] OWASP testing: {'Enabled' if owasp_enabled else 'Disabled'}")
        
        # Prepare authentication credentials if provided
        auth_credentials = None
        if auth_type != 'none' and auth_data:
            auth_credentials = {
                'type': auth_type,
                'data': auth_data,
                'session': auth_sessions.get(target)
            }
        
        # Perform scan with authentication
        result = perform_vapt_scan(
            target,
            auth_credentials=auth_credentials,
            owasp_enabled=owasp_enabled
        )

        if result['status'] == 'success':
            # Store filename for download
            scan_results['last_file'] = result['filename']
            
            print(f"[+] Scan completed: {result['filename']}")
            
            return jsonify({
                'status': 'success',
                'filename': result['filename'],
                'results': result['results']
            })
        else:
            return jsonify(result)

    except Exception as e:
        print(f"[!] Error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Scan failed: {str(e)}'
        })

@app.route('/download')
def download():
    """Handle report downloads"""
    try:
        filename = scan_results.get('last_file')
        
        if not filename:
            return jsonify({
                'status': 'error',
                'message': 'No report available for download'
            })
        
        if not os.path.exists(filename):
            return jsonify({
                'status': 'error',
                'message': 'Report file not found'
            })
        
        return send_file(
            filename,
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Download failed: {str(e)}'
        })

if __name__ == '__main__':
    print("=" * 80)
    print("              ADVANCED VAPT SCANNER PRO WITH AUTHENTICATION")
    print("          Vulnerability Assessment & Penetration Testing Tool")
    print("=" * 80)
    print("\n[+] Features:")
    print("    • Network Security Testing (DNS, Ports, Services, Vulnerabilities)")
    print("    • Web Application Security Testing")
    print("    • OWASP Top 10 Security Tests (with authentication)")
    print("    • Multiple Authentication Methods (Form, Basic, Bearer, Custom)")
    print("    • Comprehensive Excel Reports with Remediation Steps")
    print("\n[+] Server starting...")
    print("[+] Access the scanner at: http://localhost:5001")
    print("[+] Press Ctrl+C to stop the server\n")
    print("=" * 80)
    print("\n⚠️  LEGAL NOTICE: Only scan systems you own or have permission to test!")
    print("=" * 80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5001)