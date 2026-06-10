#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.

import re
import sys
from collections import defaultdict

def strip_comments_and_strings(line):
    """
    Naively strip C-style comments (//) and string literals to avoid 
    counting braces inside them. Does not handle block comments /* */ 
    spanning lines perfectly, but sufficient for typical Dafny.
    """
    # Remove strings "..."
    line = re.sub(r'".*?"', '', line)
    # Remove line comments //...
    line = re.sub(r'//.*', '', line)
    return line

def parse_dfy_source(dfy_path):
    """
    Parses the .dfy file to create a mapping of line_number -> function_name.
    Uses brace counting to determine function scope.
    """
    line_map = {}
    
    # Regex to identify start of a callable (method, function, predicate, lemma)
    # Handles:
    #   method foo...
    #   ghost method foo...
    #   twostate function foo...
    #   predicate sorted...
    def_pattern = re.compile(
        r"^\s*(?:ghost\s+|twostate\s+)?(?:lemma|method|function|predicate)\s+(?:\{:.*\}\s*)?([a-zA-Z0-9_]+)"
    )

    current_func = None
    brace_balance = 0
    start_brace_level = 0
    in_body = False

    try:
        with open(dfy_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: Source file '{dfy_path}' not found.")
        sys.exit(1)

    for i, line in enumerate(lines):
        line_num = i + 1
        clean_line = strip_comments_and_strings(line)
        
        # Check if we are starting a new definition
        if current_func is None:
            match = def_pattern.match(clean_line)
            if match:
                current_func = match.group(1)
                start_brace_level = brace_balance
                in_body = False # Waiting for the opening '{'

        # If we are inside (or tracking) a function, map this line to it
        if current_func:
            line_map[line_num] = current_func

            # Update brace counts based on cleaned line
            open_braces = clean_line.count('{')
            close_braces = clean_line.count('}')
            
            # Check if we entered the body
            if not in_body and open_braces > 0:
                in_body = True
            
            brace_balance += (open_braces - close_braces)

            # Check if we exited the function
            # We are done if we were in the body, and balance returns to (or drops below) start level
            if in_body and brace_balance <= start_brace_level:
                current_func = None
                in_body = False

    return line_map

def parse_dafny_output(content, line_map):
    """
    Parses Dafny output and attributes errors to functions using the line_map.
    """
    # Regex patterns
    verified_pattern = re.compile(r"Verified \d+/\d+ of ([a-zA-Z0-9_]+): (.*)")
    error_pattern = re.compile(r".*\((?P<line>\d+),\d+\): (?P<type>Error|Related location|Warning): (?P<msg>.*)")
    waiting_pattern = re.compile(r"Verified \d+/\d+ symbols\. Waiting for.*")

    results = defaultdict(lambda: {'lines': [], 'errors': [], 'status': 'Unknown'})
    
    # Keep track of where to append continuation lines (context, pointers)
    last_error_func = None 

    lines = content.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 1. Verification Status Lines
        match = verified_pattern.match(line)
        if match:
            func_name = match.group(1)
            desc = match.group(2)
            
            if "verified successfully" in desc:
                status_icon = "[PASS]"
                if results[func_name]['status'] == 'Unknown':
                    results[func_name]['status'] = 'Passed'
            else:
                status_icon = "[FAIL]"
                results[func_name]['status'] = 'Failed'

            results[func_name]['lines'].append(f"{status_icon} {desc}")
            continue

        # 2. Skip noise
        if waiting_pattern.match(line):
            continue

        # 3. Error / Warning Lines
        error_match = error_pattern.match(line)
        if error_match:
            line_num = int(error_match.group('line'))
            msg_type = error_match.group('type')
            msg_content = error_match.group('msg')
            
            # Determine function context from line map
            func_name = line_map.get(line_num, "Global/Unknown")
            
            # If line_map failed (e.g. error in postcondition often maps to last line of func),
            # the mapping usually covers it. If not, it falls to "Global".
            
            # If this is a Failure, mark the status
            if msg_type == 'Error':
                results[func_name]['status'] = 'Failed'

            full_msg = f"Line {line_num}: [{msg_type}] {msg_content}"
            results[func_name]['errors'].append(full_msg)
            
            last_error_func = func_name
            continue

        # 4. Context lines (pointers ^, source code snippets, related messages)
        # These usually follow an error line immediately.
        if last_error_func and ("|" in line or "^" in line or "Related message:" in line):
            results[last_error_func]['errors'].append(f"    {line}")
            continue
            
        # 5. Completion message
        if "Dafny program verifier finished" in line:
            continue

    return results

def print_report(results):
    # Sort functions alphabetically, keeping Global at the top or bottom
    sorted_funcs = sorted(results.keys())
    if "Global/Unknown" in sorted_funcs:
        sorted_funcs.remove("Global/Unknown")
        sorted_funcs.append("Global/Unknown")

    print("="*90)
    print(f"{'FUNCTION':<35} | {'STATUS':<10} | {'DETAILS'}")
    print("="*90)

    for func in sorted_funcs:
        data = results[func]
        # Skip if no interesting data (e.g. utility functions that passed silently if verbose is off)
        # But usually we want to see everything found in output.
        
        status = data['status']
        
        # ANSI Colors - only enabled if output is a terminal
        use_color = sys.stdout.isatty()
        GREEN = "\033[92m" if use_color else ""
        RED = "\033[91m" if use_color else ""
        RESET = "\033[0m" if use_color else ""

        if status == 'Passed':
            status_str = f"{GREEN}{status}{RESET}"
        elif status == 'Failed':
            status_str = f"{RED}{status}{RESET}"
        else:
            status_str = status

        print(f"{func:<35} | {status_str:<19} |")
        print("-" * 90)
        
        # Print verification steps found
        if not data['lines'] and not data['errors']:
             print("  (No output verification lines found)")
        
        for line in data['lines']:
            print(f"  {line}")
        
        # Print errors
        if data['errors']:
            print(f"\n  {RED}Errors / Warnings:{RESET}")
            for err in data['errors']:
                print(f"    {err}")
        print("="*90)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 process_dafny_output.py <source_file.dfy> <dafny_output.txt>")
        sys.exit(1)

    dfy_file = sys.argv[1]
    output_file = sys.argv[2]

    # 1. Build the Source Map
    print(f"Mapping source file: {dfy_file}...")
    line_map = parse_dfy_source(dfy_file)
    
    # 2. Parse the Output using the map
    print(f"Parsing output file: {output_file}...\n")
    try:
        with open(output_file, 'r') as f:
            content = f.read()
        
        results = parse_dafny_output(content, line_map)
        print_report(results)
        
    except FileNotFoundError:
        print(f"Error: File '{output_file}' not found.")
