import pandas as pd
import os
from django.db import transaction
from django.conf import settings
from datetime import datetime
from core.models import BulkUploadLog, Company, Tenant, Department