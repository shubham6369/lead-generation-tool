class Lead {
  final String name;
  final String phone;
  final String address;
  final String website;
  final String rating;

  Lead({
    required this.name,
    required this.phone,
    required this.address,
    required this.website,
    required this.rating,
  });

  factory Lead.fromJson(Map<String, dynamic> json) {
    return Lead(
      name: json['name']?.toString() ?? '',
      phone: json['phone']?.toString() ?? '',
      address: json['address']?.toString() ?? '',
      website: json['website']?.toString() ?? '',
      rating: json['rating']?.toString() ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'name': name,
      'phone': phone,
      'address': address,
      'website': website,
      'rating': rating,
    };
  }

  bool get hasWebsite => website.isNotEmpty && website.toUpperCase() != 'N/A';
  bool get hasPhone => phone.isNotEmpty && phone.toUpperCase() != 'N/A';
}
