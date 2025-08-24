import json
from django.core.management.base import BaseCommand
from cultural_sites.models import CulturalSite

class Command(BaseCommand):
    help = "Load Chemnitz Cultural Site records JSON data"

    def handle(self, *args, **kwargs):
        with open('Chemnitz.geojson', 'r', encoding='utf-8') as f:
            data = json.load(f)
        count = 0
        for feature in data.get('features', []):
            properties = feature.get('properties', {})
            geometry = feature.get('geometry', {})
            coordinates = geometry.get('coordinates', [None, None])

            # Extract address fields
            street = properties.get('addr:street')
            housenumber = properties.get('addr:housenumber')
            postcode = properties.get('addr:postcode')
            city = properties.get('addr:city')
            country = properties.get('addr:country')
            suburb = properties.get('addr:suburb')

            # Create formatted address (optional)
            address_parts = [street, housenumber, suburb, city, postcode, country]
            full_address = ', '.join(filter(None, address_parts))

            cultural_site, created = CulturalSite.objects.update_or_create(
                osm_id=properties.get('@id'),
                defaults={
                    'name': properties.get('name') or 'Unnamed',
                    'category': properties.get('tourism') or properties.get('amenity') or properties.get('landuse') or 'Unknown',
                    'description': properties.get('description', ''),
                    'website': properties.get('website') or properties.get('website:menu'),
                    'latitude': coordinates[1],
                    'longitude': coordinates[0],
                    'wheelchair_access': properties.get('wheelchair'),
                    'address': full_address,
                    'street': street,
                    'housenumber': housenumber,
                    'postcode': postcode,
                    'city': city,
                    'country': country,
                    'suburb': suburb,
                }
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Imported {count} cultural sites!'))
        self.stdout.write(self.style.SUCCESS("Data loaded successfully"))
