import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import '../models/lead.dart';
import '../services/api_service.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> with SingleTickerProviderStateMixin {
  final TextEditingController _businessController = TextEditingController();
  final TextEditingController _cityController = TextEditingController();
  final TextEditingController _qtyController = TextEditingController(text: '10');
  final TextEditingController _serverUrlController = TextEditingController(text: 'http://10.0.2.2:5000');
  final TextEditingController _messageTemplateController = TextEditingController(
    text: "Hi, I found {name} on Google Maps and noticed you don't have a website. We help local businesses get more clients by building professional websites. Would you be open to a quick call?",
  );

  final List<Lead> _allLeads = [];
  List<Lead> _filteredLeads = [];
  String _activeFilter = 'all';

  bool _isSearching = false;
  String _progressMsg = 'Idle';
  double _progressPct = 0.0;
  int _progressCount = 0;
  bool _showSettings = false;

  late ApiService _apiService;
  late AnimationController _pulseController;

  @override
  void initState() {
    super.initState();
    _apiService = ApiService(baseUrl: _serverUrlController.text);
    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _businessController.dispose();
    _cityController.dispose();
    _qtyController.dispose();
    _serverUrlController.dispose();
    _messageTemplateController.dispose();
    _pulseController.dispose();
    super.dispose();
  }

  void _applyFilter(String filter) {
    setState(() {
      _activeFilter = filter;
      if (filter == 'no_website') {
        _filteredLeads = _allLeads.where((lead) => !lead.hasWebsite).toList();
      } else if (filter == 'has_website') {
        _filteredLeads = _allLeads.where((lead) => lead.hasWebsite).toList();
      } else {
        _filteredLeads = List.from(_allLeads);
      }
    });
  }

  Future<void> _startScraping() async {
    final business = _businessController.text.trim();
    final city = _cityController.text.trim();
    final qty = int.tryParse(_qtyController.text) ?? 10;

    if (business.isEmpty || city.isEmpty) {
      _showToast('Please enter both Business Type and City/Area.', isError: true);
      return;
      
    }

    setState(() {
      _isSearching = true;
      _progressMsg = 'Connecting to server...';
      _progressPct = 0.0;
      _progressCount = 0;
      _allLeads.clear();
      _filteredLeads.clear();
    });

    // Update API service with current server URL
    _apiService.baseUrl = _serverUrlController.text.trim();

    try {
      final query = "$business in $city";
      final results = await _apiService.startSearch(
        query,
        qty,
        onProgress: (msg, pct, count) {
          setState(() {
            _progressMsg = msg;
            _progressPct = pct / 100.0;
            _progressCount = count;
          });
        },
      );

      setState(() {
        _allLeads.addAll(results);
        _isSearching = false;
        _progressMsg = 'Finished';
        _progressPct = 1.0;
      });
      
      _applyFilter(_activeFilter);
      _showToast('Successfully scraped ${_allLeads.length} leads!');
    } catch (e) {
      setState(() {
        _isSearching = false;
        _progressMsg = 'Error: ${e.toString().replaceAll('Exception: ', '')}';
      });
      _showToast('Error: ${e.toString()}', isError: true);
    }
  }

  Future<void> _launchUrlHelper(String urlString) async {
    final Uri url = Uri.parse(urlString);
    if (await canLaunchUrl(url)) {
      await launchUrl(url, mode: LaunchMode.externalApplication);
    } else {
      _showToast('Could not open link: $urlString', isError: true);
    }
  }

  void _sendWhatsApp(Lead lead) {
    if (!lead.hasPhone) {
      _showToast('Business has no phone number listed.', isError: true);
      return;
    }

    String phone = lead.phone.replaceAll(RegExp(r'\D'), '');
    // If no country code is present (e.g. starts with standard length), prepend 91 for India as default or keep as is.
    if (phone.length == 10) {
      phone = '91$phone';
    }

    String message = _messageTemplateController.text.replaceAll('{name}', lead.name);
    String encodedMsg = Uri.encodeComponent(message);
    String url = "https://wa.me/$phone?text=$encodedMsg";

    _launchUrlHelper(url);
  }

  void _showToast(String message, {bool isError = false}) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          message,
          style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w500),
        ),
        backgroundColor: isError ? Colors.redAccent : Colors.blueAccent,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
        duration: const Duration(seconds: 3),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final noWebCount = _allLeads.where((l) => !l.hasWebsite).length;

    return Scaffold(
      backgroundColor: const Color(0xFF0D1117),
      appBar: AppBar(
        title: const Row(
          children: [
            Text('🎯 ', style: TextStyle(fontSize: 24)),
            Text(
              'LeadGen Outreach',
              style: TextStyle(fontWeight: FontWeight.bold, letterSpacing: 0.5),
            ),
          ],
        ),
        backgroundColor: const Color(0xFF161B22),
        elevation: 0,
        actions: [
          IconButton(
            icon: Icon(
              _showSettings ? Icons.close : Icons.settings,
              color: Colors.blueAccent,
            ),
            onPressed: () {
              setState(() {
                _showSettings = !_showSettings;
              });
            },
          ),
        ],
      ),
      body: Column(
        children: [
          // Dynamic configuration panels
          AnimatedContainer(
            duration: const Duration(milliseconds: 300),
            height: _showSettings ? 280.0 : 0.0,
            child: SingleChildScrollView(
              physics: const NeverScrollableScrollPhysics(),
              child: Container(
                padding: const EdgeInsets.all(16.0),
                color: const Color(0xFF161B22),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'SETTINGS & OUTREACH',
                      style: TextStyle(
                        color: Colors.blueAccent,
                        fontWeight: FontWeight.bold,
                        fontSize: 12,
                        letterSpacing: 1.0,
                      ),
                    ),
                    const SizedBox(height: 12),
                    TextField(
                      controller: _serverUrlController,
                      style: const TextStyle(color: Colors.white, fontSize: 14),
                      decoration: InputDecoration(
                        labelText: 'Scraper Server API URL',
                        labelStyle: TextStyle(color: Colors.grey[400]),
                        hintText: 'e.g. http://192.168.1.10:5000 or Render URL',
                        hintStyle: TextStyle(color: Colors.grey[600]),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
                        enabledBorder: OutlineInputBorder(
                          borderSide: const BorderSide(color: Color(0xFF30363D)),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        prefixIcon: const Icon(Icons.dns, color: Colors.blueAccent),
                      ),
                    ),
                    const SizedBox(height: 12),
                    TextField(
                      controller: _messageTemplateController,
                      style: const TextStyle(color: Colors.white, fontSize: 13),
                      maxLines: 3,
                      decoration: InputDecoration(
                        labelText: 'WhatsApp Outreach Message Template',
                        labelStyle: TextStyle(color: Colors.grey[400]),
                        hintText: 'Use {name} for business name replacement',
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
                        enabledBorder: OutlineInputBorder(
                          borderSide: const BorderSide(color: Color(0xFF30363D)),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        helperText: 'Placeholder {name} will be auto-replaced.',
                        helperStyle: const TextStyle(color: Colors.grey, fontSize: 10),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),

          // Main scrolling area
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // Form Card
                  Card(
                    color: const Color(0xFF161B22),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                      side: const BorderSide(color: Color(0xFF30363D)),
                    ),
                    child: Padding(
                      padding: const EdgeInsets.all(18.0),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            '🔍 Search Leads',
                            style: TextStyle(
                              color: Color(0xFF93C5FD),
                              fontWeight: FontWeight.bold,
                              fontSize: 16,
                            ),
                          ),
                          const SizedBox(height: 16),
                          TextField(
                            controller: _businessController,
                            style: const TextStyle(color: Colors.white),
                            decoration: InputDecoration(
                              labelText: 'Business Type',
                              hintText: 'e.g. Restaurants, Gyms, Plumbers...',
                              enabledBorder: UnderlineInputBorder(
                                borderSide: BorderSide(color: Colors.grey[700]!),
                              ),
                            ),
                          ),
                          const SizedBox(height: 12),
                          TextField(
                            controller: _cityController,
                            style: const TextStyle(color: Colors.white),
                            decoration: InputDecoration(
                              labelText: 'City / Area',
                              hintText: 'e.g. Prayagraj, Lucknow, Mumbai...',
                              enabledBorder: UnderlineInputBorder(
                                borderSide: BorderSide(color: Colors.grey[700]!),
                              ),
                            ),
                          ),
                          const SizedBox(height: 12),
                          TextField(
                            controller: _qtyController,
                            keyboardType: TextInputType.number,
                            style: const TextStyle(color: Colors.white),
                            decoration: InputDecoration(
                              labelText: 'Number of Leads',
                              hintText: 'e.g. 10',
                              enabledBorder: UnderlineInputBorder(
                                borderSide: BorderSide(color: Colors.grey[700]!),
                              ),
                            ),
                          ),
                          const SizedBox(height: 20),
                          ElevatedButton.icon(
                            onPressed: _isSearching ? null : _startScraping,
                            style: ElevatedButton.styleFrom(
                              backgroundColor: Colors.blueAccent,
                              foregroundColor: Colors.white,
                              minimumSize: const Size.fromHeight(48),
                              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                              elevation: 4,
                            ),
                            icon: _isSearching
                                ? const SizedBox(
                                    width: 20,
                                    height: 20,
                                    child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                                  )
                                : const Icon(Icons.rocket_launch),
                            label: Text(
                              _isSearching ? 'Scraping Leads...' : 'Search Leads',
                              style: const TextStyle(fontWeight: FontWeight.bold),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),

                  // Progress Bar
                  if (_isSearching || _progressMsg != 'Idle') ...[
                    const SizedBox(height: 16),
                    Container(
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: const Color(0xFF161B22),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(color: const Color(0xFF30363D)),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              AnimatedBuilder(
                                animation: _pulseController,
                                builder: (context, child) {
                                  return Opacity(
                                    opacity: _pulseController.value,
                                    child: Container(
                                      width: 10,
                                      height: 10,
                                      decoration: const BoxDecoration(
                                        color: Colors.green,
                                        shape: BoxShape.circle,
                                      ),
                                    ),
                                  );
                                },
                              ),
                              const SizedBox(width: 8),
                              Expanded(
                                child: Text(
                                  _progressMsg,
                                  style: const TextStyle(color: Colors.white, fontSize: 13),
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                ),
                              ),
                              if (_progressCount > 0)
                                Text(
                                  '$_progressCount found',
                                  style: TextStyle(color: Colors.grey[400], fontSize: 12),
                                ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          ClipRRect(
                            borderRadius: BorderRadius.circular(8),
                            child: LinearProgressIndicator(
                              value: _progressPct,
                              backgroundColor: const Color(0xFF1C2330),
                              color: Colors.blueAccent,
                              minHeight: 6,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],

                  // Filter Chips & Headers
                  if (_allLeads.isNotEmpty) ...[
                    const SizedBox(height: 24),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          'Results (${_filteredLeads.length})',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        if (noWebCount > 0)
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                            decoration: BoxDecoration(
                              color: Colors.redAccent.withValues(alpha: 0.15),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Text(
                              '$noWebCount no website',
                              style: const TextStyle(
                                color: Colors.redAccent,
                                fontSize: 11,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    // Filters Segment
                    Row(
                      children: [
                        _buildFilterBtn('all', 'All Leads'),
                        const SizedBox(width: 8),
                        _buildFilterBtn('no_website', 'No Website'),
                        const SizedBox(width: 8),
                        _buildFilterBtn('has_website', 'Has Website'),
                      ],
                    ),
                    const SizedBox(height: 12),
                    // Results List
                    _filteredLeads.isEmpty
                        ? const Padding(
                            padding: EdgeInsets.symmetric(vertical: 40),
                            child: Center(
                              child: Text(
                                'No leads match the filter.',
                                style: TextStyle(color: Colors.grey),
                              ),
                            ),
                          )
                        : ListView.separated(
                            shrinkWrap: true,
                            physics: const NeverScrollableScrollPhysics(),
                            itemCount: _filteredLeads.length,
                            separatorBuilder: (c, i) => const SizedBox(height: 10),
                            itemBuilder: (context, index) {
                              final lead = _filteredLeads[index];
                              return _buildLeadCard(lead);
                            },
                          ),
                  ] else if (!_isSearching) ...[
                    const SizedBox(height: 48),
                    Center(
                      child: Column(
                        children: [
                          Icon(Icons.map, size: 54, color: Colors.grey[700]),
                          const SizedBox(height: 12),
                          Text(
                            'Enter search queries above to scrape Google Maps leads.',
                            textAlign: TextAlign.center,
                            style: TextStyle(color: Colors.grey[500], fontSize: 14),
                          ),
                        ],
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFilterBtn(String filter, String label) {
    final isSelected = _activeFilter == filter;
    return Expanded(
      child: GestureDetector(
        onTap: () => _applyFilter(filter),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 8),
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: isSelected ? Colors.blueAccent : const Color(0xFF1C2330),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(
              color: isSelected ? Colors.blueAccent : const Color(0xFF30363D),
            ),
          ),
          child: Text(
            label,
            style: TextStyle(
              color: isSelected ? Colors.white : Colors.grey[400],
              fontSize: 12,
              fontWeight: FontWeight.bold,
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildLeadCard(Lead lead) {
    return Card(
      color: const Color(0xFF161B22),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: const BorderSide(color: Color(0xFF30363D)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(14.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Expanded(
                  child: Text(
                    lead.name,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 15,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
                if (lead.rating.isNotEmpty && lead.rating != 'N/A')
                  Row(
                    children: [
                      const Icon(Icons.star, color: Colors.amber, size: 16),
                      const SizedBox(width: 2),
                      Text(
                        lead.rating,
                        style: const TextStyle(color: Colors.amber, fontSize: 12, fontWeight: FontWeight.bold),
                      ),
                    ],
                  ),
              ],
            ),
            const SizedBox(height: 6),
            if (lead.address.isNotEmpty)
              Text(
                lead.address,
                style: TextStyle(color: Colors.grey[400], fontSize: 12),
              ),
            const SizedBox(height: 10),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                // Website Badge
                if (lead.hasWebsite)
                  GestureDetector(
                    onTap: () => _launchUrlHelper(lead.website),
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                      decoration: BoxDecoration(
                        color: Colors.green.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(color: Colors.green.withValues(alpha: 0.3)),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(Icons.link, size: 12, color: Colors.greenAccent),
                          const SizedBox(width: 4),
                          Text(
                            lead.website.length > 25
                                ? '${lead.website.substring(0, 22)}...'
                                : lead.website,
                            style: const TextStyle(color: Colors.greenAccent, fontSize: 11),
                          ),
                        ],
                      ),
                    ),
                  )
                else
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: Colors.redAccent.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(color: Colors.redAccent.withValues(alpha: 0.3)),
                    ),
                    child: const Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(Icons.link_off, size: 12, color: Colors.redAccent),
                        SizedBox(width: 4),
                        Text(
                          'No Website',
                          style: TextStyle(color: Colors.redAccent, fontSize: 11),
                        ),
                      ],
                    ),
                  ),

                // Outreach Buttons
                Row(
                  children: [
                    if (lead.hasPhone) ...[
                      IconButton(
                        icon: const Icon(Icons.phone, color: Colors.blueAccent, size: 20),
                        onPressed: () => _launchUrlHelper('tel:${lead.phone}'),
                        tooltip: 'Call Business',
                        constraints: const BoxConstraints(),
                        padding: const EdgeInsets.all(6),
                      ),
                      const SizedBox(width: 4),
                      ElevatedButton.icon(
                        onPressed: () => _sendWhatsApp(lead),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.green[600],
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                          minimumSize: Size.zero,
                          tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                        ),
                        icon: const Icon(Icons.message, size: 14),
                        label: const Text('WhatsApp', style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold)),
                      ),
                    ] else
                      Text(
                        'No Phone',
                        style: TextStyle(color: Colors.grey[600], fontSize: 12, fontStyle: FontStyle.italic),
                      ),
                  ],
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
