"""
RBAC Utility for Maintenance Module.
Provides role-checking helpers and a decorator for API views.

Roles and their permitted actions
──────────────────────────────────
Admin             : all actions (read, create, update, delete, mass_upload,
                    transfer_approve, requisition_approve, allocate)
GM                : read, create, update, requisition_approve, allocate
Maintenance Manager: read, create, update, transfer_approve, requisition_approve, allocate
Staff User        : read only
New User          : read only (default role for newly created users)

Permissions (multi-select list stored on the user)
───────────────────────────────────────────────────
'View'    required for read
'Create'  required for create
'Edit'    required for update / delete / allocate / mass_upload

Admin role always bypasses permission checks.
Staff User and New User are locked to view-only regardless of permissions stored.
"""

from functools import wraps
from django.http import JsonResponse


# ===================================================================
# ROLE & PERMISSION CONSTANTS
# ===================================================================

ROLE_ADMIN = 'Admin'
ROLE_GM = 'GM'
ROLE_MAINTENANCE_MANAGER = 'Maintenance Manager'
ROLE_STAFF_USER = 'Staff User'
ROLE_NEW_USER = 'New User'

PERM_VIEW = 'View'
PERM_CREATE = 'Create'
PERM_EDIT = 'Edit'

# Roles that are locked to view-only regardless of their permissions list
_VIEW_ONLY_ROLES = {ROLE_STAFF_USER}

# Map each action to the minimum permission required
_ACTION_PERMISSION_MAP = {
    'read': PERM_VIEW,
    'create': PERM_CREATE,
    'update': PERM_EDIT,
    'delete': PERM_EDIT,
    'mass_upload': PERM_EDIT,
    'allocate': PERM_EDIT,
    # approval actions are role-gated, not permission-gated
    'transfer_approve': None,
    'requisition_approve': None,
}

# Role-level action whitelist (applied after permission check passes)
_ROLE_ACTION_WHITELIST = {
    ROLE_GM: {
        'read', 'create', 'update', 'requisition_approve', 'allocate'
    },
    ROLE_MAINTENANCE_MANAGER: {
        'read', 'create', 'update', 'transfer_approve', 'requisition_approve', 'allocate'
    },
}


# ===================================================================
# HELPERS
# ===================================================================

def _normalise_permissions(raw) -> list:
    """
    Ensure permissions is always a Python list of strings.
    Handles legacy single-string values and None.
    """
    if not raw:
        return [PERM_VIEW]
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        # Legacy CharField value: upgrade to list
        return [PERM_VIEW, PERM_CREATE, PERM_EDIT] if raw == 'Edit' else [PERM_VIEW]
    return [PERM_VIEW]


def get_maintenance_auth(request):
    """
    Extract the current user's maintenance role and permissions from request.user.
    Strictly relies on the authenticated request.user object.
    """
    user = request.user
    if user and user.is_authenticated:
        # Force superusers to Admin role
        if getattr(user, 'is_superuser', False):
            role = ROLE_ADMIN
        else:
            role = getattr(user, 'maintenance_role', ROLE_NEW_USER) or ROLE_NEW_USER
            
        permissions = _normalise_permissions(getattr(user, 'maintenance_permission', None))
        return (role, permissions)

    return (ROLE_NEW_USER, [PERM_VIEW])


def get_request_user(request):
    """
    Return the authenticated User object from the request.
    """
    user = request.user
    if user and user.is_authenticated:
        return user
    return None


def get_request_tenant(request):
    """
    Return the Tenant object for the authenticated user.
    Strictly backend-driven resolution via request.user.tenant.
    """
    user = request.user
    if user and user.is_authenticated and hasattr(user, 'tenant'):
        return user.tenant
    return None


def has_permission(role: str, permissions, action: str) -> bool:
    """
    Return True when the user (identified by role + permissions list) is
    allowed to perform *action*.

    Actions: 'read', 'create', 'update', 'delete', 'mass_upload',
             'transfer_approve', 'requisition_approve', 'allocate'

    Permission list examples: ['View'], ['View', 'Create', 'Edit']
    """
    permissions = _normalise_permissions(permissions)

    # Admin bypasses all checks
    if role == ROLE_ADMIN:
        return True

    # View-only roles: only 'read' is permitted
    if role in _VIEW_ONLY_ROLES:
        return action == 'read'

    # Check that the user holds the permission required for this action
    required_perm = _ACTION_PERMISSION_MAP.get(action)
    if required_perm and required_perm not in permissions:
        return False

    # Role whitelist check (GM / Maintenance Manager have action restrictions)
    allowed_actions = _ROLE_ACTION_WHITELIST.get(role)
    if allowed_actions is not None:
        return action in allowed_actions

    # Any other role with appropriate permissions can read
    return action == 'read'


# ===================================================================
# DECORATOR
# ===================================================================

def require_maintenance_role(*allowed_actions):
    """
    Class-method decorator that enforces RBAC before the view executes.

    Usage:
        @require_maintenance_role('create')
        def post(self, request):  ...

        @require_maintenance_role('update')
        def put(self, request, pk):  ...

    Pass multiple actions to allow the call through when *any* action passes:
        @require_maintenance_role('transfer_approve', 'read')
        def get(self, request):  ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            if not request.user or not request.user.is_authenticated:
                return JsonResponse(
                    {
                        'result': None,
                        'status': False,
                        'message': 'Unauthorized. Please log in.',
                        'toast': 'true',
                        'type': 'error',
                    },
                    status=401,
                )

            role, permissions = get_maintenance_auth(request)
            for action in allowed_actions:
                if has_permission(role, permissions, action):
                    request.maintenance_role = role
                    request.maintenance_permissions = permissions
                    return view_func(self, request, *args, **kwargs)

            return JsonResponse(
                {
                    'result': None,
                    'status': False,
                    'message': (
                        f'Access denied. Your role "{role}" with permissions '
                        f'{permissions} is not allowed to perform this action.'
                    ),
                    'toast': 'true',
                    'type': 'error',
                },
                status=403,
            )

        return wrapper
    return decorator
