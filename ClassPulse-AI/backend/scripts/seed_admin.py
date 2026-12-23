"""Provision an explicit passwordless administrator using a verified email."""
import os
from app.main import ensure_db
if __name__=='__main__':
 if os.getenv('SEED_ADMIN_CONFIRM')!='YES' or not os.getenv('CLASS_PULSE_ADMIN_EMAIL'):
  raise SystemExit('Set SEED_ADMIN_CONFIRM=YES and CLASS_PULSE_ADMIN_EMAIL in the environment.')
 ensure_db()
 print('Administrator provisioned; sign-in uses email OTP.')
