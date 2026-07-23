#!/bin/bash
echo "Starting Background Manager server at http://localhost:8080"
echo "--------------------------------------------------------"
echo "Admin UI: http://localhost:8080"
echo "Display:  http://localhost:8080/?url=www.costco.com"
echo "--------------------------------------------------------"
export PORT=8080
python3 server.py
