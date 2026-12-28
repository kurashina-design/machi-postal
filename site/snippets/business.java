import java.util.List;
import java.util.stream.Collectors;
import jp.kurashina.machipostal.Postal;

for (String code : new String[] {"060-8621", "100-8370", "100-0001"}) {
  List<Postal.Address> businesses = Postal.lookup(code).stream()
      .filter(entry -> entry.businessName() != null).collect(Collectors.toList());
  System.out.println(code + ": " + businesses.size());
  businesses.stream().limit(3).forEach(entry -> System.out.println("  " + entry.businessName() + " | "
      + entry.prefecture() + entry.city() + entry.town() + entry.street()));
}
