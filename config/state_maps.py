"""
State mappings and county data for all 50 US states + DC + territories.
"""

# State abbreviation to full name mapping
STATE_MAP = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 
    'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware',
    'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
    'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas',
    'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi',
    'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York',
    'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma',
    'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah',
    'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
    'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District of Columbia',
    # Territories
    'PR': 'Puerto Rico', 'GU': 'Guam', 'VI': 'Virgin Islands',
    'AS': 'American Samoa', 'MP': 'Northern Mariana Islands',
}

# Reverse mapping: full name to abbreviation
STATE_ABBREV_MAP = {v: k for k, v in STATE_MAP.items()}

# Set of full state names for quick lookup
STATE_FULL_NAMES = set(STATE_MAP.values())

# States that use "Commonwealth" instead of "State"
COMMONWEALTH_STATES = {'Kentucky', 'Massachusetts', 'Pennsylvania', 'Virginia'}

# Louisiana uses "Parish" instead of "County"
PARISH_STATES = {'Louisiana'}

# Independent cities (treated as counties)
INDEPENDENT_CITIES = {
    'Virginia': [
        'Alexandria', 'Bristol', 'Buena Vista', 'Charlottesville', 'Chesapeake',
        'Colonial Heights', 'Covington', 'Danville', 'Emporia', 'Fairfax',
        'Falls Church', 'Franklin', 'Fredericksburg', 'Galax', 'Hampton',
        'Harrisonburg', 'Hopewell', 'Lexington', 'Lynchburg', 'Manassas',
        'Manassas Park', 'Martinsville', 'Newport News', 'Norfolk', 'Norton',
        'Petersburg', 'Poquoson', 'Portsmouth', 'Radford', 'Richmond',
        'Roanoke', 'Salem', 'Staunton', 'Suffolk', 'Virginia Beach',
        'Waynesboro', 'Williamsburg', 'Winchester',
    ],
    'Maryland': ['Baltimore City'],
    'Missouri': ['St. Louis City'],
    'Nevada': ['Carson City'],
}

# Major counties by state (for validation - not exhaustive)
COUNTY_BY_STATE = {
    'Alabama': ['Jefferson', 'Mobile', 'Madison', 'Montgomery', 'Shelby', 'Baldwin', 'Tuscaloosa'],
    'Alaska': ['Anchorage', 'Fairbanks North Star', 'Matanuska-Susitna', 'Kenai Peninsula', 'Juneau'],
    'Arizona': ['Maricopa', 'Pima', 'Pinal', 'Yavapai', 'Yuma', 'Mohave', 'Coconino', 'Cochise'],
    'Arkansas': ['Pulaski', 'Benton', 'Washington', 'Sebastian', 'Faulkner', 'Saline', 'Craighead'],
    'California': [
        'Los Angeles', 'San Diego', 'Orange', 'Riverside', 'San Bernardino', 'Santa Clara',
        'Alameda', 'Sacramento', 'Contra Costa', 'Fresno', 'Kern', 'San Francisco',
        'Ventura', 'San Mateo', 'San Joaquin', 'Stanislaus', 'Sonoma', 'Tulare',
        'Santa Barbara', 'Solano', 'Monterey', 'Placer', 'Santa Cruz', 'Marin',
        'San Luis Obispo', 'Imperial',
    ],
    'Colorado': ['Denver', 'El Paso', 'Arapahoe', 'Jefferson', 'Adams', 'Larimer', 'Douglas', 'Boulder'],
    'Connecticut': ['Fairfield', 'Hartford', 'New Haven', 'New London', 'Litchfield', 'Middlesex', 'Tolland', 'Windham'],
    'Delaware': ['New Castle', 'Kent', 'Sussex'],
    'District of Columbia': ['District Of Columbia'],
    'Florida': [
        'Miami-Dade', 'Broward', 'Palm Beach', 'Hillsborough', 'Orange', 'Pinellas',
        'Duval', 'Lee', 'Polk', 'Brevard', 'Volusia', 'Pasco', 'Seminole',
        'Sarasota', 'Manatee', 'Collier', 'Marion', 'Escambia', 'Leon', 'Alachua',
        'St. Johns', 'Clay', 'Osceola', 'Lake',
    ],
    'Georgia': ['Fulton', 'Gwinnett', 'Cobb', 'DeKalb', 'Clayton', 'Cherokee', 'Forsyth', 'Henry', 'Richmond'],
    'Hawaii': ['Honolulu', 'Hawaii', 'Maui', 'Kauai'],
    'Idaho': ['Ada', 'Canyon', 'Kootenai', 'Bonneville', 'Bannock', 'Twin Falls', 'Bingham'],
    'Illinois': ['Cook', 'DuPage', 'Lake', 'Will', 'Kane', 'McHenry', 'Winnebago', 'Madison', 'St. Clair'],
    'Indiana': ['Marion', 'Lake', 'Allen', 'Hamilton', 'St. Joseph', 'Elkhart', 'Tippecanoe', 'Vanderburgh'],
    'Iowa': ['Polk', 'Linn', 'Scott', 'Johnson', 'Black Hawk', 'Woodbury', 'Dubuque', 'Story', 'Dallas'],
    'Kansas': ['Johnson', 'Sedgwick', 'Shawnee', 'Wyandotte', 'Douglas', 'Leavenworth', 'Riley'],
    'Kentucky': ['Jefferson', 'Fayette', 'Kenton', 'Boone', 'Warren', 'Hardin', 'Daviess', 'Campbell'],
    'Louisiana': ['Orleans', 'Jefferson', 'East Baton Rouge', 'St. Tammany', 'Caddo', 'Calcasieu', 'Ouachita', 'Lafayette'],
    'Maine': ['Cumberland', 'York', 'Penobscot', 'Kennebec', 'Androscoggin', 'Aroostook', 'Oxford'],
    'Maryland': ['Montgomery', 'Prince George\'s', 'Baltimore', 'Anne Arundel', 'Howard', 'Baltimore City', 'Frederick', 'Harford'],
    'Massachusetts': ['Middlesex', 'Worcester', 'Suffolk', 'Essex', 'Norfolk', 'Bristol', 'Plymouth', 'Hampden'],
    'Michigan': ['Wayne', 'Oakland', 'Macomb', 'Kent', 'Genesee', 'Washtenaw', 'Ingham', 'Ottawa', 'Kalamazoo'],
    'Minnesota': ['Hennepin', 'Ramsey', 'Dakota', 'Anoka', 'Washington', 'St. Louis', 'Olmsted', 'Scott'],
    'Mississippi': ['Hinds', 'Harrison', 'DeSoto', 'Rankin', 'Jackson', 'Madison', 'Lee', 'Forrest'],
    'Missouri': ['St. Louis', 'Jackson', 'St. Charles', 'St. Louis City', 'Greene', 'Clay', 'Jefferson', 'Boone'],
    'Montana': ['Yellowstone', 'Missoula', 'Gallatin', 'Flathead', 'Cascade', 'Lewis And Clark', 'Ravalli'],
    'Nebraska': ['Douglas', 'Lancaster', 'Sarpy', 'Hall', 'Buffalo', 'Scotts Bluff', 'Lincoln', 'Madison'],
    'Nevada': ['Clark', 'Washoe', 'Carson City', 'Douglas', 'Elko', 'Lyon', 'Nye'],
    'New Hampshire': ['Hillsborough', 'Rockingham', 'Merrimack', 'Strafford', 'Grafton', 'Cheshire', 'Belknap'],
    'New Jersey': ['Bergen', 'Middlesex', 'Essex', 'Hudson', 'Monmouth', 'Ocean', 'Union', 'Passaic', 'Camden', 'Morris', 'Mercer'],
    'New Mexico': ['Bernalillo', 'Dona Ana', 'Santa Fe', 'Sandoval', 'San Juan', 'Valencia', 'McKinley', 'Lea'],
    'New York': ['Kings', 'Queens', 'New York', 'Suffolk', 'Bronx', 'Nassau', 'Westchester', 'Erie', 'Monroe', 'Richmond'],
    'North Carolina': ['Mecklenburg', 'Wake', 'Guilford', 'Forsyth', 'Cumberland', 'Durham', 'Buncombe', 'Gaston', 'New Hanover'],
    'North Dakota': ['Cass', 'Burleigh', 'Grand Forks', 'Ward', 'Williams', 'Stark', 'Morton'],
    'Ohio': ['Cuyahoga', 'Franklin', 'Hamilton', 'Summit', 'Montgomery', 'Lucas', 'Butler', 'Stark', 'Lorain'],
    'Oklahoma': ['Oklahoma', 'Tulsa', 'Cleveland', 'Canadian', 'Comanche', 'Rogers', 'Payne', 'Garfield'],
    'Oregon': ['Multnomah', 'Washington', 'Clackamas', 'Lane', 'Marion', 'Jackson', 'Deschutes', 'Linn'],
    'Pennsylvania': ['Philadelphia', 'Allegheny', 'Montgomery', 'Bucks', 'Delaware', 'Lancaster', 'Chester', 'York', 'Berks'],
    'Rhode Island': ['Providence', 'Kent', 'Washington', 'Newport', 'Bristol'],
    'South Carolina': ['Greenville', 'Richland', 'Charleston', 'Horry', 'Spartanburg', 'Lexington', 'York', 'Berkeley'],
    'South Dakota': ['Minnehaha', 'Pennington', 'Lincoln', 'Brown', 'Brookings', 'Codington', 'Meade'],
    'Tennessee': ['Shelby', 'Davidson', 'Knox', 'Hamilton', 'Rutherford', 'Williamson', 'Sumner', 'Montgomery'],
    'Texas': [
        'Harris', 'Dallas', 'Tarrant', 'Bexar', 'Travis', 'Collin', 'Denton', 'Hidalgo',
        'Fort Bend', 'El Paso', 'Williamson', 'Montgomery', 'Nueces', 'Galveston', 'Cameron',
    ],
    'Utah': ['Salt Lake', 'Utah', 'Davis', 'Weber', 'Washington', 'Cache', 'Tooele', 'Box Elder'],
    'Vermont': ['Chittenden', 'Rutland', 'Washington', 'Windsor', 'Franklin', 'Addison', 'Bennington'],
    'Virginia': ['Fairfax', 'Prince William', 'Loudoun', 'Virginia Beach', 'Chesterfield', 'Henrico', 'Norfolk', 'Arlington', 'Richmond'],
    'Washington': ['King', 'Pierce', 'Snohomish', 'Spokane', 'Clark', 'Thurston', 'Kitsap', 'Yakima', 'Whatcom'],
    'West Virginia': ['Kanawha', 'Berkeley', 'Cabell', 'Monongalia', 'Wood', 'Raleigh', 'Putnam', 'Harrison'],
    'Wisconsin': ['Milwaukee', 'Dane', 'Waukesha', 'Brown', 'Racine', 'Outagamie', 'Winnebago', 'Kenosha'],
    'Wyoming': ['Laramie', 'Natrona', 'Campbell', 'Sweetwater', 'Fremont', 'Albany', 'Sheridan'],
}


def get_state_from_abbrev(abbrev: str) -> str | None:
    """Convert state abbreviation to full name."""
    return STATE_MAP.get(abbrev.upper())


def get_abbrev_from_state(state: str) -> str | None:
    """Convert full state name to abbreviation."""
    return STATE_ABBREV_MAP.get(state)


def is_valid_state(state: str) -> bool:
    """Check if a string is a valid state name."""
    return state in STATE_FULL_NAMES


def is_valid_county_for_state(county: str, state: str) -> bool:
    """Check if a county is valid for a given state."""
    if state not in COUNTY_BY_STATE:
        return True  # Can't validate, assume valid
    
    counties = COUNTY_BY_STATE[state]
    # Case-insensitive comparison
    county_lower = county.lower()
    return any(c.lower() == county_lower for c in counties)


def uses_parish(state: str) -> bool:
    """Check if state uses 'Parish' instead of 'County' (Louisiana)."""
    return state in PARISH_STATES


def is_commonwealth(state: str) -> bool:
    """Check if state uses 'Commonwealth' instead of 'State'."""
    return state in COMMONWEALTH_STATES

