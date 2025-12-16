"""Initial schema - consolidated from 26 migrations

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-12-15

This migration consolidates all previous migrations (001-025) into a single
initial schema setup. It creates all DCIM tables based on the current model definitions.

Tables created:
- dcim_user, dcim_user_token (auth)
- dcim_location, dcim_building, dcim_wing, dcim_floor, dcim_datacenter (infrastructure)
- dcim_rack (rack management)
- dcim_make, dcim_device_type, dcim_model (device catalog)
- dcim_device (devices)
- dcim_asset_owner, dcim_applications_mapped, dcim_environment (metadata)
- dcim_audit_log (auditing)
- dcim_rbac_role, dcim_rbac_user_role, dcim_user_location_access (RBAC)
- dcim_menu, dcim_sub_menu, dcim_rbac_role_sub_menu_access (menu/permissions)
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import oracle

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all DCIM tables."""
    
    # User and Authentication
    op.create_table(
        'dcim_user',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('email', sa.String(length=100), nullable=False),
        sa.Column('full_name', sa.String(length=100), nullable=True),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username'),
        sa.UniqueConstraint('email'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_user_token',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('token', sa.String(length=500), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['dcim.dcim_user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('token'),
        schema='dcim'
    )
    
    # Infrastructure Hierarchy
    op.create_table(
        'dcim_location',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_location_name', 'dcim_location', ['name'], unique=False, schema='dcim')
    
    op.create_table(
        'dcim_building',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_wing',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['building_id'], ['dcim.dcim_building.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_wing_building_id', 'dcim_wing', ['building_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_wing_location_id', 'dcim_wing', ['location_id'], unique=False, schema='dcim')
    
    op.create_table(
        'dcim_floor',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('wing_id', sa.Integer(), nullable=False),
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['wing_id'], ['dcim.dcim_wing.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['building_id'], ['dcim.dcim_building.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_floor_building_id', 'dcim_floor', ['building_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_floor_location_id', 'dcim_floor', ['location_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_floor_wing_id', 'dcim_floor', ['wing_id'], unique=False, schema='dcim')
    
    op.create_table(
        'dcim_datacenter',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('floor_id', sa.Integer(), nullable=False),
        sa.Column('wing_id', sa.Integer(), nullable=False),
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['floor_id'], ['dcim.dcim_floor.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wing_id'], ['dcim.dcim_wing.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['building_id'], ['dcim.dcim_building.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    
    # Rack Management
    op.create_table(
        'dcim_rack',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('datacenter_id', sa.Integer(), nullable=False),
        sa.Column('floor_id', sa.Integer(), nullable=False),
        sa.Column('wing_id', sa.Integer(), nullable=False),
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.Column('height', sa.Integer(), nullable=True),
        sa.Column('width_mm', sa.Integer(), nullable=True),
        sa.Column('depth_mm', sa.Integer(), nullable=True),
        sa.Column('space_used', sa.Integer(), nullable=True),
        sa.Column('space_available', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('last_updated', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['datacenter_id'], ['dcim.dcim_datacenter.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['floor_id'], ['dcim.dcim_floor.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wing_id'], ['dcim.dcim_wing.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['building_id'], ['dcim.dcim_building.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_rack_building_id', 'dcim_rack', ['building_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_rack_datacenter_id', 'dcim_rack', ['datacenter_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_rack_floor_id', 'dcim_rack', ['floor_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_rack_location_id', 'dcim_rack', ['location_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_rack_name', 'dcim_rack', ['name'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_rack_wing_id', 'dcim_rack', ['wing_id'], unique=False, schema='dcim')
    
    # Device Catalog
    op.create_table(
        'dcim_make',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_make_name', 'dcim_make', ['name'], unique=False, schema='dcim')
    
    op.create_table(
        'dcim_device_type',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('make_id', sa.Integer(), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['make_id'], ['dcim.dcim_make.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_device_type_make_id', 'dcim_device_type', ['make_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_device_type_name', 'dcim_device_type', ['name'], unique=False, schema='dcim')
    
    op.create_table(
        'dcim_model',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('make_id', sa.Integer(), nullable=False),
        sa.Column('device_type_id', sa.Integer(), nullable=False),
        sa.Column('height', sa.Integer(), nullable=True),
        sa.Column('width_mm', sa.Integer(), nullable=True),
        sa.Column('depth_mm', sa.Integer(), nullable=True),
        sa.Column('weight_kg', sa.Integer(), nullable=True),
        sa.Column('power_watts', sa.Integer(), nullable=True),
        sa.Column('front_image', sa.String(), nullable=True),  # Base64 encoded
        sa.Column('rear_image', sa.String(), nullable=True),   # Base64 encoded
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['make_id'], ['dcim.dcim_make.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['device_type_id'], ['dcim.dcim_device_type.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    op.create_index('ix_dcim_dcim_model_device_type_id', 'dcim_model', ['device_type_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_model_make_id', 'dcim_model', ['make_id'], unique=False, schema='dcim')
    op.create_index('ix_dcim_dcim_model_name', 'dcim_model', ['name'], unique=False, schema='dcim')
    
    # Metadata Tables
    op.create_table(
        'dcim_asset_owner',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_applications_mapped',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_environment',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    
    # Devices
    op.create_table(
        'dcim_device',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('model_id', sa.Integer(), nullable=False),
        sa.Column('make_id', sa.Integer(), nullable=False),
        sa.Column('devicetype_id', sa.Integer(), nullable=False),
        sa.Column('rack_id', sa.Integer(), nullable=False),
        sa.Column('datacenter_id', sa.Integer(), nullable=False),
        sa.Column('floor_id', sa.Integer(), nullable=False),
        sa.Column('wings_id', sa.Integer(), nullable=False),
        sa.Column('building_id', sa.Integer(), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.Column('applications_mapped_id', sa.Integer(), nullable=True),
        sa.Column('asset_owner_id', sa.Integer(), nullable=True),
        sa.Column('environment_id', sa.Integer(), nullable=True),
        sa.Column('ip', sa.String(length=50), nullable=True),
        sa.Column('serial_number', sa.String(length=100), nullable=True),
        sa.Column('asset_tag', sa.String(length=100), nullable=True),
        sa.Column('position', sa.Integer(), nullable=True),
        sa.Column('space_required', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True),
        sa.Column('purchase_date', sa.Date(), nullable=True),
        sa.Column('warranty_expiry', sa.Date(), nullable=True),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('last_updated', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['model_id'], ['dcim.dcim_model.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['make_id'], ['dcim.dcim_make.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['devicetype_id'], ['dcim.dcim_device_type.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['rack_id'], ['dcim.dcim_rack.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['datacenter_id'], ['dcim.dcim_datacenter.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['floor_id'], ['dcim.dcim_floor.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wings_id'], ['dcim.dcim_wing.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['building_id'], ['dcim.dcim_building.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['applications_mapped_id'], ['dcim.dcim_applications_mapped.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['asset_owner_id'], ['dcim.dcim_asset_owner.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['environment_id'], ['dcim.dcim_environment.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    
    # Audit Log
    op.create_table(
        'dcim_audit_log',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('action', sa.String(length=50), nullable=False),
        sa.Column('entity_type', sa.String(length=50), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('changes', sa.String(length=1000), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['dcim.dcim_user.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    
    # RBAC Tables
    op.create_table(
        'dcim_rbac_role',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_rbac_user_role',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['dcim.dcim_user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['role_id'], ['dcim.dcim_rbac_role.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_user_location_access',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('location_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['dcim.dcim_user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['location_id'], ['dcim.dcim_location.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    
    # Menu and Permissions
    op.create_table(
        'dcim_menu',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_sub_menu',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('menu_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['menu_id'], ['dcim.dcim_menu.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )
    
    op.create_table(
        'dcim_rbac_role_sub_menu_access',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('sub_menu_id', sa.Integer(), nullable=False),
        sa.Column('can_view', sa.Boolean(), nullable=True),
        sa.Column('can_create', sa.Boolean(), nullable=True),
        sa.Column('can_edit', sa.Boolean(), nullable=True),
        sa.Column('can_delete', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['role_id'], ['dcim.dcim_rbac_role.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['sub_menu_id'], ['dcim.dcim_sub_menu.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='dcim'
    )


def downgrade() -> None:
    """Drop all DCIM tables."""
    op.drop_table('dcim_rbac_role_sub_menu_access', schema='dcim')
    op.drop_table('dcim_sub_menu', schema='dcim')
    op.drop_table('dcim_menu', schema='dcim')
    op.drop_table('dcim_user_location_access', schema='dcim')
    op.drop_table('dcim_rbac_user_role', schema='dcim')
    op.drop_table('dcim_rbac_role', schema='dcim')
    op.drop_table('dcim_audit_log', schema='dcim')
    op.drop_table('dcim_device', schema='dcim')
    op.drop_table('dcim_environment', schema='dcim')
    op.drop_table('dcim_applications_mapped', schema='dcim')
    op.drop_table('dcim_asset_owner', schema='dcim')
    op.drop_table('dcim_model', schema='dcim')
    op.drop_table('dcim_device_type', schema='dcim')
    op.drop_table('dcim_make', schema='dcim')
    op.drop_table('dcim_rack', schema='dcim')
    op.drop_table('dcim_datacenter', schema='dcim')
    op.drop_table('dcim_floor', schema='dcim')
    op.drop_table('dcim_wing', schema='dcim')
    op.drop_table('dcim_building', schema='dcim')
    op.drop_table('dcim_location', schema='dcim')
    op.drop_table('dcim_user_token', schema='dcim')
    op.drop_table('dcim_user', schema='dcim')
