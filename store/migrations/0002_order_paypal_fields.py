from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='paypal_order_id',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='order',
            name='is_paid',
            field=models.BooleanField(default=False),
        ),
        migrations.AlterField(
            model_name='order',
            name='payment_method',
            field=models.CharField(
                max_length=50,
                default='COD',
                choices=[
                    ('COD', 'Cash on Delivery'),
                    ('UPI', 'UPI / PhonePe / GPay'),
                    ('Card', 'Credit / Debit Card'),
                    ('PayPal', 'PayPal'),
                ],
            ),
        ),
    ]
