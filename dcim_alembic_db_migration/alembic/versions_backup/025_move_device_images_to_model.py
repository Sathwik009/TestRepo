"""move_device_images_to_model

Revision ID: 025_move_device_images_to_model
Revises: 024_add_custom_image_fields_to_device
Create Date: 2024-03-22 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '025_move_device_images_to_model'
down_revision = '024_add_custom_image_fields_to_device'
branch_labels = None
depends_on = None


def upgrade():
    # 1. Add front_image and rear_image to dcim_model
    # We use Text to support Base64 strings if needed, matching previous device implementation
    op.add_column('dcim_model', sa.Column('front_image', sa.Text(), nullable=True), schema='dcim')
    op.add_column('dcim_model', sa.Column('rear_image', sa.Text(), nullable=True), schema='dcim')

    # 2. Add model_id to dcim_device
    op.add_column('dcim_device', sa.Column('model_id', sa.Integer(), nullable=True), schema='dcim')
    op.create_foreign_key(
        'fk_dcim_device_model_id',
        'dcim_device', 'dcim_model',
        ['model_id'], ['id'],
        source_schema='dcim', referent_schema='dcim',
        ondelete='SET NULL'
    )

    # 3. Drop front_image and rear_image from dcim_device
    # Note: This effectively deletes existing image data on devices, as per plan.
    op.drop_column('dcim_device', 'front_image', schema='dcim')
    op.drop_column('dcim_device', 'rear_image', schema='dcim')


def downgrade():
    # 1. Add back columns to dcim_device
    op.add_column('dcim_device', sa.Column('front_image', sa.String(), nullable=True), schema='dcim')
    op.add_column('dcim_device', sa.Column('rear_image', sa.String(), nullable=True), schema='dcim')

    # 2. Drop model_id from dcim_device
    op.drop_constraint('fk_dcim_device_model_id', 'dcim_device', schema='dcim', type_='foreignkey')
    op.drop_column('dcim_device', 'model_id', schema='dcim')

    # 3. Drop columns from dcim_model
    op.drop_column('dcim_model', 'front_image', schema='dcim')
    op.drop_column('dcim_model', 'rear_image', schema='dcim')
