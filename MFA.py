#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MFA.py - Multi-factor authentication demo (TOTP, as in Google Authenticator)

Original script: christer, 26 Sep 2021 (A7010E, Lab 3, Exercise 2).
Modified by:     Group 22 - Thank-God Chisom Williams, thawil-6, 22 September, 2026.

How it works:
  - The server (this script) and the phone share one secret (SECRET below).
  - The QR code carries that secret to Google Authenticator.
  - Every 30 seconds both sides compute the same 6-digit code:
        code = Truncate(HMAC-SHA1(SECRET, floor(unix_time / 30))) mod 10^6
  - Login succeeds only if the typed code equals the server's current code.
"""

import sys
import matplotlib.pyplot as plt
import pyotp
import qrcode

multiFactorAuthEnabled = False

# ---------------------------------------------------------------------------
# See this as a local database hosting user and password.
# Use made-up values: they are stored in plain text in this file.
correctUsername = "Thank-God Chisom Williams"          # [EDIT 2]  e.g. "Add your name here - just as I did"
correctPassword = "Lab3-Group22@"          # [EDIT 3]  e.g. "Lab3-Group22@"

# Shared TOTP secret. Must be base32: letters A-Z and digits 2-7 only.
# Exercise 2, Q1: replace "AnInitialSecrecy" with a new base32 secret here.
SECRET = "GROUPTWENTYTWOAPPLIEDSECURITYLAB"                  # [EDIT 4 - only for Q1]
# ---------------------------------------------------------------------------


# Function for verifying username and password
def login():
    username = input("Enter your username: ")
    password = input("Enter your password: ")

    if username == correctUsername and password == correctPassword:
        return True
    else:
        return False


# Enables multi-factor authentication
def registerMFA():
    global t, multiFactorAuthEnabled

    t = pyotp.TOTP(SECRET)
    auth_str = t.provisioning_uri(name='MG@AppliedComputerSecurity',
                                  issuer_name='AppliedComputerSecurity')
    img = qrcode.make(auth_str)
    #plt.imshow(img)               # Use this line Instead for Yellow QR code
    plt.imshow(img, cmap='gray')  # Use this line Instead for Black-and-white QR code
    plt.axis('off')
    plt.show(block=False)   # keep the QR window open while we wait for Enter
    plt.pause(0.1)          # give the window time to draw
    input("Scan the QR-code with Google Authenticator and press Enter")
    plt.close()
    multiFactorAuthEnabled = True


# The menu takes your choice and enables you to login with or without MFA
def menu():
    alt = input("""
                      A: Register for Multifactor Authentication
                      B: Login
                      Q: Quit
                     Enter your choice: """)
    if alt == "A" or alt == "a":
        registerMFA()
    elif alt == "B" or alt == "b":
        if login() == False:
            print("\nNo such user or the password is incorrect!")
        elif multiFactorAuthEnabled == True:
            multiFactorAuth = input("Enter code: ").strip()
            if multiFactorAuth == t.now():
                print("\nThe login was successfull!")
            else:
                print("\nWrong authentication code entered!")
        else:
            print("\nThe login was successfull!")
    elif alt == "Q" or alt == "q":
        sys.exit()
    menu()


print("!!!!!!!!!!!!! Welcome to a MF-Authentication Demo !!!!!!!!!!!!!")
print()
menu()
